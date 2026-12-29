"""DaaviSetu claim routes: the pre-authorisation information sheet and what the case proposes for it, PDF and ZIP package
downloads, the claim-form schema, and insurer template inspection/filling."""

import logging
from typing import Any, Dict, List, NoReturn, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.contract import file_response
from app import daavisetu_playbooks as playbooks
from app.case_auth import require_case_access
from app.clinical import service as clinical_service
from app.clinical.context import load_entity_records
from app.config import settings
from app.consent import require_case_consent
from app.database import get_db
from app.models import DaaviSetuClaim, KadiCase
from app.services import daavisetu_claims as sheets
from app.services.case_context import load_case_entities
from daavisetu.readiness import render_readiness_text
# Import daavisetu packages
from daavisetu.generator import ClaimPackage
from daavisetu.package_assembler import build_claim_package_zip
from daavisetu.schema import get_claim_form_json_schema
from daavisetu.form_filler import fill_pdf_form, list_form_fields, FormFieldInfo, MalformedPdfError
from daavisetu.fill_validation import validate_filled_pdf
from daavisetu.sheet_progress import HOSPITAL_FIELDS, HospitalField, SheetProgress

logger = logging.getLogger("arogyarakshak.api.daavisetu")
router = APIRouter()


# --- Pydantic Schemas ---------------------------------------------------------
class PreAuthFormRequest(BaseModel):
    """What the person typed or said yes to. Nothing else reaches the sheet (ADR-069).

    A field that is left out is never filled in from the case: the request is refused with 422, which names the fields
    the case has an unconfirmed value for and the fields that are missing.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    policy_number: str = Field(..., min_length=1, max_length=60, description="Insurance policy ID")
    patient_name: str = Field(..., min_length=1, max_length=200, description="Full name of the patient")
    hospital_name: Optional[str] = Field(None, max_length=300, description="Network hospital name")
    diagnosis: Optional[str] = Field(None, max_length=600, description="Clinical diagnosis or ICD-10 code")
    treatment_plan: Optional[str] = Field(None, max_length=600, description="Proposed surgical/medical procedure")
    estimated_cost: Optional[float] = Field(
        None, ge=0, le=1_000_000_000, allow_inf_nan=False, description="Estimated treatment cost in rupees"
    )
    sum_insured: Optional[float] = Field(
        None,
        ge=0,
        le=1_000_000_000,
        allow_inf_nan=False,
        description="Policy's maximum sum insured, as declared by the policyholder. "
        "Policy-limit validation (#84) is skipped when omitted.",
    )
    left_for_hospital: List[HospitalField] = Field(
        default_factory=list, max_length=len(HOSPITAL_FIELDS),
        description="Fields the person leaves for the hospital on purpose. The sheet says so in the box.",
    )


def _refuse(message: str, **fields: Any) -> NoReturn:
    raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail={"message": message, **fields})


def _refuse_failed(failed: sheets.SheetCheckFailed) -> NoReturn:
    _refuse(sheets.failed_message(failed.problems), failed_fields=[p.model_dump() for p in failed.problems])


# --- Route Implementations ----------------------------------------------------

@router.get("/cases/{case_id}/claim/progress", response_model=SheetProgress)
async def sheet_progress(
    case_id: str, case: KadiCase = Depends(require_case_access), db: AsyncSession = Depends(get_db)
):
    """What is on the sheet, what the case proposes and waits for a yes, and what is missing. Proposals are not values."""
    require_case_consent(case)
    return await sheets.progress_of(db, case)


@router.post("/cases/{case_id}/claim", response_model=ClaimPackage, status_code=status.HTTP_200_OK)
async def generate_pre_auth_form(
    case_id: str,
    req: PreAuthFormRequest,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Makes the information sheet from the values sent, reads it back, and stores it. A value the case only proposes is
    never used: leave a field out and the request is refused."""
    require_case_consent(case)
    try:
        return await sheets.submit_sheet(
            db, case, req.model_dump(exclude={"left_for_hospital", "sum_insured"}), req.left_for_hospital, req.sum_insured
        )
    except sheets.SheetNotComplete as open_fields:
        _refuse(open_fields.message, missing_fields=open_fields.missing, unconfirmed_fields=open_fields.unconfirmed)
    except sheets.SheetCheckFailed as failed:
        _refuse_failed(failed)


async def _load_submitted_claim(case_id: str, db: AsyncSession) -> DaaviSetuClaim:
    """The case's confirmed sheet, or 409: a download never starts from a reconstructed default."""
    try:
        return await sheets.sheet_to_print(db, case_id)
    except sheets.NoSheet:
        detail = (
            "No pre-authorization claim has been submitted for this case. "
            f"POST /api/v1/daavisetu/cases/{case_id}/claim first."
        )
    except sheets.SheetNotConfirmed:
        detail = (
            "This sheet was made before every value had to be confirmed. Open DaaviSetu, check each value "
            "and make the sheet again."
        )
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)


def _checked_pdf(record: DaaviSetuClaim) -> bytes:
    try:
        return sheets.sheet_pdf(record)
    except sheets.SheetCheckFailed as failed:
        _refuse_failed(failed)


@router.get("/cases/{case_id}/claim/pdf", response_class=Response, responses=file_response("application/pdf"))
async def download_preauth_pdf(
    case_id: str,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Downloads the pre-authorisation information sheet (PDF), which is not an official form.

    Renders strictly from the claim submitted via POST .../claim, and reads the finished file back first (#82): if a
    value is not found whole in its box, no file is returned and the answer (422) names the field.
    """
    require_case_consent(case)
    claim_record = await _load_submitted_claim(case_id, db)
    return Response(
        content=_checked_pdf(claim_record),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=preauth_{case_id}.pdf"},
    )


@router.get("/cases/{case_id}/claim/package", response_class=Response, responses=file_response("application/zip"))
async def download_claim_package(
    case_id: str,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Downloads a ZIP claim package (#81): the pre-auth PDF, a redacted case-summary
    text excerpt (if Kadi extracted one), and a manifest disclosing exactly what is and
    is not included — see daavisetu.package_assembler for why the original scanned bill
    cannot be included (ArogyaRakshak's zero-retention policy never stores it).
    """
    require_case_consent(case)
    claim_record = await _load_submitted_claim(case_id, db)
    pdf_bytes = _checked_pdf(claim_record)

    text_entities = await load_case_entities(
        db, case_id, ["document_text"], module="daavisetu", context="entities"
    )
    text_entity = text_entities[0] if text_entities else None
    case_summary_text = text_entity.value if text_entity else None

    # ADR-011: the generic readiness checklist, reflecting only clinical facts a named
    # reviewer actually decided. Institution playbooks are private and not applied here.
    readiness = playbooks.build_report(
        await load_entity_records(db, case_id),
        case.total_charged,
        await clinical_service.latest_fact_decisions(db, case_id),
        None,
    )

    zip_bytes = build_claim_package_zip(
        claim_id=claim_record.id,
        case_id=case_id,
        preauth_pdf_bytes=pdf_bytes,
        case_summary_text=case_summary_text,
        readiness_text=render_readiness_text(readiness),
    )
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename=claim_package_{case_id}.zip"},
    )


@router.get("/claim-form-schema")
async def claim_form_schema() -> Dict[str, Any]:
    """Returns the universal claim form JSON Schema (#79): DaaviSetu's canonical claim
    fields, annotated with the sheet section each maps to. Static and
    case-independent, so it takes no case_id and no consent check."""
    return get_claim_form_json_schema()


async def _read_template_upload(template: UploadFile) -> bytes:
    """Reads an uploaded template PDF with the same size guard Kadi's document
    upload uses — an unbounded read here is the same DoS vector, just on a
    different endpoint."""
    template_bytes = await template.read(settings.max_upload_bytes + 1)
    if len(template_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Template exceeds the {settings.max_upload_bytes // (1024 * 1024)} MB limit.",
        )
    return template_bytes


@router.post("/claim-template/inspect", response_model=List[FormFieldInfo])
async def inspect_claim_template(template: UploadFile = File(...)):
    """Lists the fillable AcroForm field names in a caller-supplied PDF (#80), so a
    user can map DaaviSetu's canonical field names (see /claim-form-schema, #79) onto
    their own insurer's real template. ArogyaRakshak ships no insurer's proprietary
    form of its own — the caller supplies their own."""
    template_bytes = await _read_template_upload(template)
    try:
        return list_form_fields(template_bytes)
    except MalformedPdfError as e:
        # SEC-12: a corrupted/non-PDF upload is a client error, not a server crash.
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(e))


@router.post("/cases/{case_id}/claim/fill-template", response_class=Response, responses=file_response("application/pdf"))
async def fill_claim_template(
    case_id: str,
    template: UploadFile = File(...),
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Fills a caller-supplied fillable PDF template with this case's submitted claim
    fields (#80). The template's AcroForm field names must match DaaviSetu's canonical
    names (patient_name, policy_number, hospital_name, diagnosis, treatment_plan,
    estimated_cost) — use POST /claim-template/inspect first to check a template's
    actual field names before relying on this to fill it correctly.

    The filled file is read back (#82). If a value is wrong, cut off or not printable, or no field has a matching name,
    no file is returned and the answer (422) names the fields. X-Fill-Check names the values the template has no field for."""
    require_case_consent(case)
    claim_record = await _load_submitted_claim(case_id, db)
    claim_input = sheets.claim_data_from_record(claim_record)

    template_bytes = await _read_template_upload(template)
    field_values = {
        "patient_name": claim_input.patient_name,
        "policy_number": claim_input.policy_number,
        "hospital_name": claim_input.hospital_name,
        "diagnosis": claim_input.diagnosis,
        "treatment_plan": claim_input.treatment_plan,
        "estimated_cost": "" if claim_input.estimated_cost is None else f"{claim_input.estimated_cost:,.2f}",
    }
    # A box left for the hospital stays as it is on the template.
    field_values = {name: value for name, value in field_values.items() if value}
    try:
        filled_bytes = fill_pdf_form(template_bytes, field_values)
        # #82: read the filled file back and check each value landed intact and printable.
        fill_check = validate_filled_pdf(filled_bytes, field_values)
    except MalformedPdfError as e:
        # SEC-12: a corrupted/non-PDF upload is a client error, not a server crash.
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(e))

    if fill_check.nothing_filled:
        _refuse("No field on this form has a name we can fill in, so no file was made.")
    if fill_check.unfit_fields:
        _refuse(
            "The form was not filled in: some values would be wrong, cut off or unreadable on paper.",
            failed_fields=[{"field": c.field_name, "reason": c.status} for c in fill_check.unfit_fields],
        )

    return Response(
        content=filled_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=filled_template_{case_id}.pdf",
            # Field names only (no values), so no patient data leaves in the header.
            "X-Fill-Check": fill_check.header_value(),
        },
    )

"""
DawaCheck API Endpoints.

Handles medicine price benchmarking against NPPA ceiling rates.
"""

import logging
from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.account_auth import require_principal
from app.api.contract import Number
from app.api.uploads import checked_upload, reader_busy
from app.case_auth import require_case_access
from app.consent import require_case_consent
from app.database import get_db
from app.models import KadiCase
from app.services.accounts import Principal
from app.services.dawacheck_benchmarks import (  # noqa: F401 — re-exported for existing importers
    CaseMedicineBenchmark,
    _lookup_generic_mapping,
    _persist_generic_mapping,
    build_case_medicine_benchmarks,
)
from app.services.medicine_photo import MedicinePhotoResponse, OcrBusy, PhotoKind, read_medicine_photo
from kadi.explanation import Explanation, ProvenanceClass
# Import dawacheck packages
from dawacheck.bill_check import MAX_LINES, MedicineBillCheck, MedicineLine, check_bill
from dawacheck.reference_data import LATEST_ORDER, PRICES_FROM, in_words
from dawacheck.checker import (
    REFERENCE_SOURCE,
    benchmark_medicine,
    explain_refusal,
    MedicineBenchmark,
)
from dawacheck.explain import explain_medicine
from dawacheck.prescription_translator import (
    translate_prescription_shorthand,
    PrescriptionTranslation,
)

logger = logging.getLogger("arogyarakshak.api.dawacheck")
router = APIRouter()


# --- Pydantic Schemas ---------------------------------------------------------
class BenchRequest(BaseModel):
    brand_name: str = Field(..., description="Brand name of the medicine", json_schema_extra={"example": "Paracetamol 650mg"})
    mrp: Number = Field(
        ...,
        description="The price paid, on the basis given in `price_basis`. Without `price_basis` the "
        "legacy contract applies: per tablet/unit, unless the name itself states a pack (e.g. '15s').",
        json_schema_extra={"example": 3.5},
    )
    price_basis: Optional[Literal["PER_UNIT", "PER_STRIP", "PER_PACK", "LINE_TOTAL", "UNKNOWN"]] = Field(
        None, description="What `mrp` buys: one unit, one strip, one pack, or a total for `quantity` units."
    )
    units_per_pack: Optional[Number] = Field(None, description="Units in one strip/pack (PER_STRIP / PER_PACK).")
    quantity: Optional[Number] = Field(None, description="Units the amount covers (LINE_TOTAL).")


class CheckBillRequest(BaseModel):
    lines: List[MedicineLine] = Field(..., min_length=1, max_length=MAX_LINES, description="The medicine lines, each confirmed by the person.")


class TranslateInstructionsRequest(BaseModel):
    instructions: str = Field(
        ...,
        description="Free-text doctor instructions containing dosage-frequency shorthand.",
        json_schema_extra={"example": "Tab. Dolo 650mg TDS x 5 days"},
    )
    language: str = Field(
        "en", description="Target language for the translated meaning: en, hi, or mr."
    )


class ExplainedBenchmark(MedicineBenchmark):
    """`MedicineBenchmark` plus its explanation trail (manual check)."""

    explanation: Optional[Explanation] = None


# --- Route Implementations ----------------------------------------------------

@router.post("/benchmark", response_model=ExplainedBenchmark, status_code=status.HTTP_200_OK)
async def check_medicine_pricing(req: BenchRequest):
    """Checks medicine MRP against NPPA Schedule-I ceiling price list."""
    benchmark = benchmark_medicine(
        brand_name=req.brand_name,
        mrp=req.mrp,
        price_basis=req.price_basis,
        units_per_pack=req.units_per_pack,
        quantity=req.quantity,
    )
    if not benchmark:
        # Do not imply the medicine is uncontrolled: it is only absent from the list, or not stated clearly enough.
        refusal = explain_refusal(req.brand_name)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "message": refusal or (
                    f"'{req.brand_name}' is not in ArogyaRakshak's reference price list. "
                    "This does NOT mean the medicine is exempt from price control. The list holds "
                    f"NPPA's general ceiling orders up to {in_words(LATEST_ORDER or PRICES_FROM)}, not the prices fixed for one "
                    "company's product. Check the NPPA portal before drawing any conclusion."
                ),
                "brand_name": req.brand_name,
                "data_source": REFERENCE_SOURCE,
            },
        )
    return ExplainedBenchmark(
        **benchmark.model_dump(),
        explanation=explain_medicine(
            brand_name=req.brand_name,
            benchmark=benchmark,
            name_provenance=ProvenanceClass.USER_ENTERED,
            trust_code="USER_ENTERED",
            trust_label="Entered by you for a manual check",
            trust_detail="Nothing was read from a document; the name and price are exactly what you typed.",
            entered_by_user=True,
        ),
    )


@router.post("/check-bill", response_model=MedicineBillCheck, status_code=status.HTTP_200_OK)
async def check_medicine_bill(req: CheckBillRequest):
    """Checks every medicine line of a bill at once and adds up what was paid above the ceilings (ADR-067).

    Request-body-only, like `/benchmark`: it reads no case and stores nothing. A line is compared only
    when its ingredients, strengths, dosage form, release form and quantity are all stated and agree with
    one row of the list; any other line says what is missing or different. Amounts are decimal strings,
    and `total_above` is the sum of `above_by` over the lines.
    """
    return check_bill(req.lines)


@router.post("/medicines/read", response_model=MedicinePhotoResponse, status_code=status.HTTP_200_OK)
async def read_medicines_from_photo(
    response: Response,
    kind: PhotoKind = Form(..., description="What the photo shows. The person says so; it is not guessed."),
    file: UploadFile = File(..., description="A photo of one strip, box or bottle, or a printed prescription (photo, PDF or text)."),
    principal: Principal = Depends(require_principal),
):
    """
    Reads the medicines on a pack or a printed prescription and gives them back as bill lines to correct, each value with the words
    it came from (ADR-078). Nothing is compared and nothing is stored: the photo and the result exist only for this request. If one
    ingredient cannot be read, no name is given, because half of a combination is another medicine. Handwriting is not read.
    """
    try:
        result = await read_medicine_photo(kind, await checked_upload(file), file.filename or "")
    except OcrBusy:
        raise reader_busy() from None
    response.headers["Cache-Control"] = "no-store"  # the result quotes the person's prescription
    return result


@router.post(
    "/translate-instructions",
    response_model=PrescriptionTranslation,
    status_code=status.HTTP_200_OK,
)
async def translate_instructions(req: TranslateInstructionsRequest):
    """Expands Latin-derived prescription frequency shorthand (TDS, BD, HS, ...) into
    plain language, in the requested language (#97).

    Request-body-only, like `/benchmark` — reads no case context, so it is exempt from
    cross-module consent by design (see app.consent). Only the fixed, standard
    abbreviation set in dawacheck.prescription_translator.SHORTHAND_REFERENCE is
    translated; anything else is returned in `unrecognized_tokens` rather than guessed.
    """
    if req.language not in ("en", "hi", "mr"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Unsupported language '{req.language}'. Use en, hi, or mr.",
        )
    return translate_prescription_shorthand(req.instructions, language=req.language)  # type: ignore[arg-type]


@router.get(
    "/cases/{case_id}/benchmark",
    response_model=List[CaseMedicineBenchmark],
    status_code=status.HTTP_200_OK,
)
async def benchmark_case_medicines(
    case_id: str,
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """Benchmarks every medicine Kadi extracted for this case against NPPA ceiling prices.

    DawaCheck's `/benchmark` route takes all its input from the request body and reads
    no case context, so it is exempt from cross-module consent by design (see
    app.consent). This route is different: it reads entities extracted from the case's
    *uploaded documents* (via Kadi, potentially populated by BillNyay's bill parsing),
    so — like BillNyay and DaaviSetu — it requires the case's consent_opt_in
    (`require_case_consent`) before returning anything.
    """
    require_case_consent(case)
    results = await build_case_medicine_benchmarks(case_id, db)
    await db.commit()
    return results


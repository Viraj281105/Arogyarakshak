"""Reading one paper of a case: the policy schedule, the discharge summary or a printed prescription (ADR-077). Nothing is stored."""

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.uploads import checked_upload, reader_busy
from app.case_auth import require_case_access
from app.database import get_db
from app.models import KadiCase
from app.services.case_papers import MAX_TYPED_PAPER_CHARS, OcrBusy, PaperReadResponse, read_paper_file, read_typed_paper
from kadi.case_documents import DocumentType

router = APIRouter()


@router.post("/cases/{case_id}/papers/read", response_model=PaperReadResponse)
async def read_case_paper(
    case_id: str,
    response: Response,
    document_type: DocumentType = Form(..., description="Which paper it is. The person says so; it is not guessed."),
    file: Optional[UploadFile] = File(None, description="The paper: PDF, photo or text. Send this or paper_text."),
    paper_text: Optional[str] = Form(None, max_length=MAX_TYPED_PAPER_CHARS, description="The paper's words, pasted. Send this or file."),
    case: KadiCase = Depends(require_case_access),
    db: AsyncSession = Depends(get_db),
):
    """
    Reads one paper and proposes its values, each with the words it came from, and lists what does not match the confirmed facts of the
    case. Medical words are copied, not explained. A line of a prescription that cannot be read comes back as it is printed, marked unread.
    Nothing is stored: the paper and the result exist only for this request. To keep a value, the person confirms it and it is saved
    with the case's facts.
    """
    typed = (paper_text or "").strip()
    if bool(typed) == (file is not None):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Send the paper as a file or as text, one of the two.")
    try:
        if file is not None:
            result = await read_paper_file(db, case, document_type, await checked_upload(file), file.filename or "")
        else:
            result = await read_typed_paper(db, case, document_type, typed)
    except OcrBusy:
        raise reader_busy() from None
    response.headers["Cache-Control"] = "no-store"  # the result quotes the person's paper
    return result

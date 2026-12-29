"""What every route that reads an uploaded paper checks first, and its answer while the reader is occupied."""

import os

from fastapi import HTTPException, UploadFile, status

from app.config import settings
from app.services.denial_letter import ALLOWED_LETTER_EXTENSIONS


async def checked_upload(file: UploadFile) -> bytes:
    """The bytes of a letter, a policy or another paper, once its type and size are allowed."""
    extension = os.path.splitext(file.filename or "")[1].lower()
    if extension not in ALLOWED_LETTER_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported document type. Allowed: " + ", ".join(sorted(ALLOWED_LETTER_EXTENSIONS)),
        )
    file_bytes = await file.read(settings.max_upload_bytes + 1)
    if not file_bytes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty document uploaded")
    if len(file_bytes) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=f"Document exceeds the {settings.max_upload_bytes // (1024 * 1024)} MB upload limit.",
        )
    return file_bytes


def reader_busy() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="The document reader is busy. Please try again in a moment.",
        headers={"Retry-After": "10"},
    )

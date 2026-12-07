import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from backend.config import settings
from backend.models import User
from backend.auth import require_space_manager

router = APIRouter(prefix="/api", tags=["File Uploads"])

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@router.post("/upload")
async def upload_attachment(
    file: UploadFile = File(...),
    current_user: User = Depends(require_space_manager)
):
    # Validate extension
    file_ext = os.path.splitext(file.filename or "")[1].lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format '{file_ext}'. Allowed formats: PDF, JPG, JPEG, PNG."
        )

    # Read content & validate size
    content = await file.read(MAX_FILE_SIZE + 1)
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds maximum limit of 10 MB."
        )

    signatures = {".pdf": b"%PDF-", ".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff"}
    if not content.startswith(signatures[file_ext]):
        raise HTTPException(400, "File content does not match extension")

    # Generate unique filename to prevent path traversal & collisions
    unique_filename = f"{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    attachment_url = f"/static/uploads/{unique_filename}"
    return {
        "filename": file.filename,
        "attachment_url": attachment_url,
        "size_bytes": len(content)
    }

from pathlib import Path
import uuid

from fastapi import UploadFile

from app.core.config import settings


async def save_file(file: UploadFile):
    # Ensure upload directory exists
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Preserve original extension
    extension = Path(file.filename).suffix

    # Generate unique filename
    filename = f"{uuid.uuid4()}{extension}"

    # Create full path
    filepath = upload_dir / filename

    # Save uploaded file
    with open(filepath, "wb") as buffer:
        buffer.write(await file.read())

    # Store POSIX path so it works on Windows and Linux
    return filename, filepath.as_posix()
import os
import uuid

from fastapi import UploadFile

from app.core.config import settings


async def save_file(file: UploadFile):

    extension = os.path.splitext(file.filename)[1]

    filename = f"{uuid.uuid4()}{extension}"

    filepath = os.path.join(settings.UPLOAD_DIR, filename)

    with open(filepath, "wb") as buffer:
        buffer.write(await file.read())

    return filename, filepath
from pathlib import Path

from PIL import Image
from pdf2image import convert_from_path
import pytesseract


async def extract_text(filepath: str) -> str:
    # Normalize path so it works across Windows and Linux
    path = Path(filepath.replace("\\", "/"))

    if path.suffix.lower() == ".pdf":
        images = convert_from_path(str(path))

        text = ""

        for image in images:
            text += pytesseract.image_to_string(image)
            text += "\n"

        return text.strip()

    image = Image.open(path)

    return pytesseract.image_to_string(image)
import fitz
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from a text-based PDF using PyMuPDF.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    document = fitz.open(path)

    extracted_text = ""

    for page in document:
        extracted_text += page.get_text()

    document.close()

    return extracted_text.strip()
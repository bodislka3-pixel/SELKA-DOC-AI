from pathlib import Path
import pdfplumber


def extract_pdf(file_path):
    """
    Extract text from each page of a PDF file.

    Returns a list of dictionaries containing:
    - source_file
    - page_number
    - text
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("The provided file must be a PDF.")

    results = []

    with pdfplumber.open(path) as pdf:
        for page_number, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""

            results.append({
                "source_file": path.name,
                "page_number": page_number,
                "text": text.strip()
            })

    return results
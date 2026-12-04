
from pathlib import Path
from tempfile import gettempdir

import pdfplumber

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4


TEST_DIR = Path(gettempdir()) / "selka_ocr_tests"

PAGE_WIDTH, PAGE_HEIGHT = A4

TEST_CASES = [
    ("test_ar.png", "scanned_ar.pdf"),
    ("test_fr.png", "scanned_fr.pdf")
]


def create_scanned_pdf(image_name, pdf_name):

    image_path = TEST_DIR / image_name
    pdf_path = TEST_DIR / pdf_name

    if not image_path.exists():
        raise FileNotFoundError(
            f"Test image not found: {image_path}"
        )

    pdf = canvas.Canvas(
        str(pdf_path),
        pagesize=A4
    )

    pdf.drawImage(
        str(image_path),
        0,
        0,
        width=PAGE_WIDTH,
        height=PAGE_HEIGHT,
        preserveAspectRatio=True,
        anchor="c"
    )

    pdf.save()

    # Confirm that no native text layer exists.
    with pdfplumber.open(pdf_path) as document:
        extracted = [
            (page.extract_text() or "").strip()
            for page in document.pages
        ]

    native_text_length = sum(
        len(text) for text in extracted
    )

    if native_text_length != 0:
        raise RuntimeError(
            f"{pdf_name} unexpectedly contains native text."
        )

    print(f"CREATED: {pdf_path}")
    print(f"NATIVE TEXT CHARACTERS: {native_text_length}")


def main():

    for image_name, pdf_name in TEST_CASES:
        create_scanned_pdf(image_name, pdf_name)

    print("RESULT: SCANNED PDF CREATION PASS")


if __name__ == "__main__":
    main()

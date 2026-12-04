
import sys
import shutil
from pathlib import Path
from tempfile import gettempdir

import pdfplumber
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from processor import process_pdf
from assistant import ask_question
from storage import get_chunks

TEMP_DIR = Path(gettempdir()) / "selka_ocr_tests"

AR_IMAGE = TEMP_DIR / "test_ar.png"
FR_IMAGE = TEMP_DIR / "test_fr.png"

PDF_PATH = TEMP_DIR / "scanned_multilingual_2pages.pdf"
DB_PATH = TEMP_DIR / "multilingual_ocr_validation.sqlite"
INDEX_DIR = TEMP_DIR / "multilingual_ocr_index"


def main():
    if not AR_IMAGE.exists() or not FR_IMAGE.exists():
        raise FileNotFoundError(
            "Test images are missing. Run create_ocr_test_images.py first."
        )

    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    if DB_PATH.exists():
        DB_PATH.unlink()

    if INDEX_DIR.exists():
        shutil.rmtree(INDEX_DIR)

    pdf = canvas.Canvas(str(PDF_PATH), pagesize=A4)

    for image_path in (AR_IMAGE, FR_IMAGE):
        pdf.drawImage(
            str(image_path),
            0,
            0,
            width=A4[0],
            height=A4[1],
            preserveAspectRatio=True,
            anchor="c"
        )
        pdf.showPage()

    pdf.save()

    with pdfplumber.open(PDF_PATH) as document:
        assert len(document.pages) == 2
        assert all(not (page.extract_text() or "").strip()
                   for page in document.pages)

    print("PDF CHECK: 2 scanned pages, no native text")

    result = process_pdf(
        str(PDF_PATH),
        str(DB_PATH),
        str(INDEX_DIR)
    )
    print("PROCESS RESULT:", result)

    chunks = get_chunks(str(DB_PATH))

    for chunk in chunks:
        print(
            "\nOCR PAGE:",
            chunk["page_number"],
            "\nTEXT:",
            chunk["text"]
        )

    ar_result = ask_question(
        str(INDEX_DIR),
        "ما اسم الموظف المذكور في الوثيقة؟"
    )

    fr_result = ask_question(
        str(INDEX_DIR),
        "Quelle est la référence du document ?"
    )

    print("\nARABIC SOURCES:", ar_result["sources"])
    print("ARABIC ANSWER:", ar_result["answer"])

    print("\nFRENCH SOURCES:", fr_result["sources"])
    print("FRENCH ANSWER:", fr_result["answer"])

    expected_ar = [{
        "source_file": PDF_PATH.name,
        "page_number": 1
    }]

    expected_fr = [{
        "source_file": PDF_PATH.name,
        "page_number": 2
    }]

    assert ar_result["sources"] == expected_ar
    assert fr_result["sources"] == expected_fr
    assert "أحمد محمد" in ar_result["answer"]
    assert "ADM-2026-001" in fr_result["answer"]

    print("\nRESULT: MULTI-PAGE OCR AND RAG PASS")


if __name__ == "__main__":
    main()

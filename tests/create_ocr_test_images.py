
from pathlib import Path
from tempfile import gettempdir

import pdfplumber


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = Path(gettempdir()) / "selka_ocr_tests"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

for name in ("test_ar", "test_fr"):

    pdf_path = DATA_DIR / f"{name}.pdf"

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"Test PDF not found: {pdf_path}"
        )

    with pdfplumber.open(pdf_path) as pdf:

        if not pdf.pages:
            raise ValueError(f"PDF has no pages: {name}")

        image_path = OUTPUT_DIR / f"{name}.png"

        pdf.pages[0].to_image(
            resolution=300
        ).save(str(image_path), format="PNG")

        print(f"CREATED: {image_path}")

print("RESULT: IMAGE CREATION PASS")

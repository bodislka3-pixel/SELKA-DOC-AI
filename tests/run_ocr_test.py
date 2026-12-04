
from pathlib import Path
from tempfile import gettempdir

from PIL import Image
import pytesseract


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

TEST_DIR = Path(gettempdir()) / "selka_ocr_tests"

MODES = [3, 4, 6, 11]


def diagnose(image_name, language):
    image_path = TEST_DIR / image_name

    with Image.open(image_path) as image:
        for mode in MODES:
            config = f"--oem 1 --psm {mode}"

            text = pytesseract.image_to_string(
                image,
                lang=language,
                config=config
            )

            output = TEST_DIR / (
                f"{Path(image_name).stem}_psm{mode}.txt"
            )

            output.write_text(text, encoding="utf-8")

            print(f"\n===== {image_name} | PSM {mode} =====")
            print(text)
            print(f"CHARACTERS: {len(text.strip())}")
            print(f"SAVED: {output}")


def main():
    diagnose("test_ar.png", "ara+eng")
    diagnose("test_fr.png", "fra+eng")

    print("\nOCR DIAGNOSTICS COMPLETED")


if __name__ == "__main__":
    main()

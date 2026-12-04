
import os
import re
import shutil
import unicodedata

from difflib import SequenceMatcher
from pathlib import Path

import pdfplumber


DEFAULT_TESSERACT_PATH = Path(
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

DEFAULT_OCR_LANGUAGES = "ara+fra+eng"
DEFAULT_OCR_DPI = 300
OCR_PSM_MODES = (6, 11)


def _configure_tesseract():
    """Configure and return pytesseract."""

    try:
        import pytesseract
    except ImportError as error:
        raise RuntimeError(
            "pytesseract is not installed in the active Python environment."
        ) from error

    configured_path = os.environ.get("TESSERACT_CMD")

    if configured_path:
        executable = Path(configured_path)

        if not executable.is_file():
            raise FileNotFoundError(
                f"Tesseract executable not found: {executable}"
            )

    elif DEFAULT_TESSERACT_PATH.is_file():
        executable = DEFAULT_TESSERACT_PATH

    else:
        discovered_path = shutil.which("tesseract")

        if not discovered_path:
            raise RuntimeError(
                "Tesseract was not found. Install it or configure "
                "the TESSERACT_CMD environment variable."
            )

        executable = Path(discovered_path)

    pytesseract.pytesseract.tesseract_cmd = str(executable)

    return pytesseract


def _normalize_line(text):
    """Normalize a line only for comparison, not for final output."""

    text = unicodedata.normalize("NFKC", text)

    return "".join(
        character.casefold()
        for character in text
        if character.isalnum()
    )


def _similarity(first, second):
    first_normalized = _normalize_line(first)
    second_normalized = _normalize_line(second)

    if not first_normalized or not second_normalized:
        return 0.0

    return SequenceMatcher(
        None,
        first_normalized,
        second_normalized,
        autojunk=False
    ).ratio()


def _find_matching_line(candidate, lines, threshold=0.72):
    """Find a sufficiently similar existing line."""

    best_index = None
    best_score = 0.0

    for index, line in enumerate(lines):
        score = _similarity(candidate, line)

        if score > best_score:
            best_score = score
            best_index = index

    if best_score >= threshold:
        return best_index

    return None


def _merge_ocr_results(primary_text, secondary_text):
    """
    Merge two OCR results while avoiding repeated lines.

    Primary result: PSM 6.
    Secondary result: PSM 11.

    Original OCR lines are preserved. Similarity is used
    only to decide whether a secondary line is a duplicate.
    """

    merged = [
        line.strip()
        for line in primary_text.splitlines()
        if line.strip()
    ]

    secondary_lines = [
        line.strip()
        for line in secondary_text.splitlines()
        if line.strip()
    ]

    previous_anchor = None

    for position, line in enumerate(secondary_lines):

        match_index = _find_matching_line(line, merged)

        if match_index is not None:
            previous_anchor = merged[match_index]
            continue

        next_anchor = None

        for future_line in secondary_lines[position + 1:]:
            future_index = _find_matching_line(
                future_line,
                merged
            )

            if future_index is not None:
                next_anchor = merged[future_index]
                break

        if previous_anchor is not None:
            try:
                insertion_index = merged.index(previous_anchor) + 1
            except ValueError:
                insertion_index = len(merged)

        elif next_anchor is not None:
            insertion_index = merged.index(next_anchor)

        else:
            insertion_index = len(merged)

        merged.insert(insertion_index, line)
        previous_anchor = line

    return "\n".join(merged)


def _extract_ocr_text(
    page,
    languages=DEFAULT_OCR_LANGUAGES,
    dpi=DEFAULT_OCR_DPI
):
    """Extract text from a scanned PDF page using Tesseract."""

    pytesseract = _configure_tesseract()

    try:
        page_image = page.to_image(
            resolution=dpi,
            antialias=True
        ).original

        primary_text = pytesseract.image_to_string(
            page_image,
            lang=languages,
            config="--oem 1 --psm 6"
        )

        secondary_text = pytesseract.image_to_string(
            page_image,
            lang=languages,
            config="--oem 1 --psm 11"
        )

    except Exception as error:
        raise RuntimeError(
            f"OCR failed on PDF page {page.page_number}: {error}"
        ) from error

    return _merge_ocr_results(
        primary_text,
        secondary_text
    ).strip()


def extract_pdf(
    file_path,
    ocr_languages=DEFAULT_OCR_LANGUAGES,
    ocr_dpi=DEFAULT_OCR_DPI
):
    """
    Extract text from every page of a PDF.

    First attempts native PDF text extraction.
    If a page has no extractable text, OCR is used.

    Returns a list containing:
    - source_file
    - page_number
    - text
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError(
            "The provided file must be a PDF."
        )

    if ocr_dpi <= 0:
        raise ValueError(
            "OCR DPI must be greater than zero."
        )

    results = []

    with pdfplumber.open(path) as pdf:

        for page_number, page in enumerate(
            pdf.pages,
            start=1
        ):

            native_text = (
                page.extract_text() or ""
            ).strip()

            if native_text:
                text = native_text

            else:
                text = _extract_ocr_text(
                    page=page,
                    languages=ocr_languages,
                    dpi=ocr_dpi
                )

            results.append({
                "source_file": path.name,
                "page_number": page_number,
                "text": text.strip()
            })

    return results

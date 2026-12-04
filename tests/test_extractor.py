
import sys
import unittest

from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from extractor import extract_pdf


class TestPDFExtractor(unittest.TestCase):

    def setUp(self):
        self.data_dir = PROJECT_ROOT / "data"
        self.test_pdf = self.data_dir / "test_fr.pdf"

    def create_mock_pdf(self, pages):
        """Create a mocked PDF document with the supplied pages."""

        mock_pdf = MagicMock()
        mock_pdf.__enter__.return_value.pages = pages

        return mock_pdf

    def test_extract_french_pdf(self):
        pdf_path = self.data_dir / "test_fr.pdf"

        result = extract_pdf(pdf_path)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["source_file"], "test_fr.pdf")
        self.assertEqual(result[0]["page_number"], 1)
        self.assertIn("ADM-2026-001", result[0]["text"])

    def test_missing_file(self):
        pdf_path = self.data_dir / "missing.pdf"

        with self.assertRaises(FileNotFoundError):
            extract_pdf(pdf_path)

    def test_non_pdf_file(self):
        file_path = PROJECT_ROOT / "README.md"

        with self.assertRaises(ValueError):
            extract_pdf(file_path)

    def test_native_text_does_not_trigger_ocr(self):
        """Native PDF text should be extracted without OCR."""

        page = MagicMock()
        page.extract_text.return_value = "Native PDF document text."

        mock_pdf = self.create_mock_pdf([page])

        with patch(
            "extractor.pdfplumber.open",
            return_value=mock_pdf
        ), patch(
            "extractor._extract_ocr_text"
        ) as mock_ocr:

            result = extract_pdf(self.test_pdf)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["text"],
            "Native PDF document text."
        )

        mock_ocr.assert_not_called()

    def test_scanned_page_triggers_ocr(self):
        """A page without native text should use OCR."""

        page = MagicMock()
        page.extract_text.return_value = ""

        mock_pdf = self.create_mock_pdf([page])

        with patch(
            "extractor.pdfplumber.open",
            return_value=mock_pdf
        ), patch(
            "extractor._extract_ocr_text",
            return_value="Recognized scanned document text."
        ) as mock_ocr:

            result = extract_pdf(self.test_pdf)

        self.assertEqual(len(result), 1)
        self.assertEqual(
            result[0]["text"],
            "Recognized scanned document text."
        )

        mock_ocr.assert_called_once_with(
            page=page,
            languages="ara+fra+eng",
            dpi=300
        )

    def test_mixed_pdf_extracts_each_page_correctly(self):
        """Native and scanned pages should be processed separately."""

        native_page = MagicMock()
        native_page.extract_text.return_value = "Native page text."

        scanned_page = MagicMock()
        scanned_page.extract_text.return_value = ""

        final_native_page = MagicMock()
        final_native_page.extract_text.return_value = "Final native page."

        mock_pdf = self.create_mock_pdf([
            native_page,
            scanned_page,
            final_native_page
        ])

        with patch(
            "extractor.pdfplumber.open",
            return_value=mock_pdf
        ), patch(
            "extractor._extract_ocr_text",
            return_value="OCR page text."
        ) as mock_ocr:

            result = extract_pdf(self.test_pdf)

        self.assertEqual(len(result), 3)

        self.assertEqual(
            [item["page_number"] for item in result],
            [1, 2, 3]
        )

        self.assertEqual(
            [item["text"] for item in result],
            [
                "Native page text.",
                "OCR page text.",
                "Final native page."
            ]
        )

        self.assertEqual(
            mock_ocr.call_count,
            1
        )

    def test_ocr_errors_are_not_silently_ignored(self):
        """OCR errors should propagate instead of returning empty text."""

        page = MagicMock()
        page.extract_text.return_value = ""

        mock_pdf = self.create_mock_pdf([page])

        with patch(
            "extractor.pdfplumber.open",
            return_value=mock_pdf
        ), patch(
            "extractor._extract_ocr_text",
            side_effect=RuntimeError("Simulated OCR failure")
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated OCR failure"
            ):
                extract_pdf(self.test_pdf)


if __name__ == "__main__":
    unittest.main(verbosity=2)

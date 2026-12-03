import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from extractor import extract_pdf


class TestPDFExtractor(unittest.TestCase):

    def setUp(self):
        self.data_dir = PROJECT_ROOT / "data"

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from chunker import chunk_pages


class TestChunker(unittest.TestCase):

    def setUp(self):
        self.pages = [{
            "source_file": "test_fr.pdf",
            "page_number": 1,
            "text": "A" * 1200
        }]

    def test_chunk_count(self):
        chunks = chunk_pages(
            self.pages,
            chunk_size=500,
            overlap=50
        )
        self.assertEqual(len(chunks), 3)

    def test_chunk_size(self):
        chunks = chunk_pages(
            self.pages,
            chunk_size=500,
            overlap=50
        )

        for chunk in chunks:
            self.assertLessEqual(len(chunk["text"]), 500)

    def test_overlap(self):
        chunks = chunk_pages(
            self.pages,
            chunk_size=500,
            overlap=50
        )

        self.assertEqual(
            chunks[0]["text"][-50:],
            chunks[1]["text"][:50]
        )

    def test_metadata_preservation(self):
        chunks = chunk_pages(self.pages)

        for chunk in chunks:
            self.assertEqual(chunk["source_file"], "test_fr.pdf")
            self.assertEqual(chunk["page_number"], 1)
            self.assertTrue(chunk["chunk_id"])
            self.assertTrue(chunk["text"])

    def test_empty_page(self):
        pages = [{
            "source_file": "empty.pdf",
            "page_number": 1,
            "text": ""
        }]

        self.assertEqual(chunk_pages(pages), [])

    def test_invalid_chunk_size(self):
        with self.assertRaises(ValueError):
            chunk_pages(self.pages, chunk_size=0)

    def test_invalid_overlap(self):
        with self.assertRaises(ValueError):
            chunk_pages(self.pages, chunk_size=100, overlap=100)


if __name__ == "__main__":
    unittest.main(verbosity=2)
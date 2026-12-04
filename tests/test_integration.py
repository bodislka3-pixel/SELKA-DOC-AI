import unittest
import tempfile
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from storage import initialize_database, save_chunks, get_chunks
from search_engine import index_chunks, search_chunks


class TestIntegration(unittest.TestCase):

    def test_storage_and_search_pipeline(self):
        with tempfile.TemporaryDirectory() as temp:
            db_path = Path(temp) / "test.db"
            index_path = Path(temp) / "index"

            chunks = [
                {
                    "chunk_id": "chunk-001",
                    "text": "Demande de certificat de travail",
                    "source_file": "test_fr.pdf",
                    "page_number": 1
                },
                {
                    "chunk_id": "chunk-002",
                    "text": "Attestation de salaire",
                    "source_file": "test_fr.pdf",
                    "page_number": 2
                }
            ]

            initialize_database(db_path)
            save_chunks(db_path, chunks)

            stored_chunks = get_chunks(db_path)
            self.assertEqual(len(stored_chunks), 2)

            index_chunks(index_path, stored_chunks)

            results = search_chunks(index_path, "certificat")

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0]["chunk_id"], "chunk-001")
            self.assertEqual(results[0]["source_file"], "test_fr.pdf")
            self.assertEqual(results[0]["page_number"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
import unittest
import sqlite3
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from storage import initialize_database, save_chunks, get_chunks


class TestStorage(unittest.TestCase):

    def test_save_and_retrieve_chunks(self):
        temp = tempfile.mkdtemp()

        try:
            db_path = Path(temp) / "test.db"

            chunks = [
                {
                    "chunk_id": "chunk-001",
                    "text": "Demande de certificat de travail",
                    "source_file": "test_fr.pdf",
                    "page_number": 1
                },
                {
                    "chunk_id": "chunk-002",
                    "text": "Attestation de travail",
                    "source_file": "test_fr.pdf",
                    "page_number": 2
                }
            ]

            initialize_database(db_path)
            saved = save_chunks(db_path, chunks)
            retrieved = get_chunks(db_path)

            self.assertEqual(saved, 2)
            self.assertEqual(len(retrieved), 2)
            self.assertEqual(retrieved[0]["source_file"], "test_fr.pdf")
            self.assertEqual(retrieved[1]["page_number"], 2)

        finally:
            sqlite3.connect(db_path).close()
            import shutil
            shutil.rmtree(temp)


if __name__ == "__main__":
    unittest.main(verbosity=2)
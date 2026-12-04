
import sys
import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

sys.path.insert(0, str(SRC))

import processor

from storage import (
    replace_file_chunks,
    get_file_chunks
)

from search_engine import (
    index_chunks,
    get_indexed_source
)


class TestProcessorRollback(unittest.TestCase):

    def test_restores_previous_state_when_indexing_fails(self):

        pdf_path = ROOT / "data" / "test_fr.pdf"

        self.assertTrue(
            pdf_path.exists(),
            "Test PDF file is missing."
        )

        with tempfile.TemporaryDirectory() as temp_dir:

            db_path = Path(temp_dir) / "test.db"
            index_dir = Path(temp_dir) / "index"

            old_chunk = {
                "chunk_id": "old-chunk-001",
                "text": "OLD DOCUMENT VERSION",
                "source_file": "test_fr.pdf",
                "page_number": 1
            }

            # Save the original document in SQLite.
            replace_file_chunks(
                db_path,
                "test_fr.pdf",
                [old_chunk]
            )

            # Save the original document in Whoosh.
            index_chunks(
                index_dir,
                [old_chunk]
            )

            # Keep the real replacement function.
            original_replace = processor.replace_indexed_source

            # Simulate a Whoosh failure, then allow restoration.
            with patch.object(
                processor,
                "replace_indexed_source",
                side_effect=[
                    RuntimeError("Simulated Whoosh failure"),
                    original_replace
                ]
            ) as mocked_replace:

                with self.assertRaisesRegex(
                    RuntimeError,
                    "previous document state was restored"
                ):

                    processor.process_pdf(
                        pdf_path=pdf_path,
                        db_path=db_path,
                        index_dir=index_dir
                    )

            # Verify that SQLite contains the old document.
            restored_db = get_file_chunks(
                db_path,
                "test_fr.pdf"
            )

            self.assertEqual(
                restored_db,
                [old_chunk]
            )

            # Verify that Whoosh contains the old document.
            restored_index = get_indexed_source(
                index_dir,
                "test_fr.pdf"
            )

            self.assertEqual(
                restored_index,
                [old_chunk]
            )

            self.assertEqual(
                mocked_replace.call_count,
                2
            )


if __name__ == "__main__":
    unittest.main()

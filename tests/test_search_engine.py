import unittest

from whoosh.fields import Schema, TEXT, ID
from whoosh.filedb.filestore import RamStorage
from whoosh.qparser import QueryParser


class TestWhooshSearch(unittest.TestCase):

    def test_create_index_and_search(self):

        schema = Schema(
            source=ID(stored=True),
            content=TEXT(stored=True)
        )

        storage = RamStorage()
        index = storage.create_index(schema)

        writer = index.writer()
        writer.add_document(
            source="test_fr.pdf",
            content="Demande de certificat de travail"
        )
        writer.commit()

        with index.searcher() as searcher:
            query = QueryParser(
                "content", index.schema
            ).parse("certificat")

            results = searcher.search(query)

            self.assertEqual(len(results), 1)
            self.assertEqual(
                results[0]["source"], "test_fr.pdf"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
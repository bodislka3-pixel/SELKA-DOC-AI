from pathlib import Path

from whoosh import index
from whoosh.fields import Schema, ID, TEXT, NUMERIC
from whoosh.qparser import QueryParser


def initialize_index(index_dir):
    path = Path(index_dir)
    path.mkdir(parents=True, exist_ok=True)

    if index.exists_in(str(path)):
        return index.open_dir(str(path))

    schema = Schema(
        chunk_id=ID(stored=True, unique=True),
        source_file=ID(stored=True),
        page_number=NUMERIC(stored=True),
        text=TEXT(stored=True)
    )

    return index.create_in(str(path), schema)


def index_chunks(index_dir, chunks):
    ix = initialize_index(index_dir)
    writer = ix.writer()

    try:
        for chunk in chunks:
            writer.update_document(
                chunk_id=chunk["chunk_id"],
                source_file=chunk["source_file"],
                page_number=int(chunk["page_number"]),
                text=chunk["text"]
            )

        writer.commit()

    except Exception:
        writer.cancel()
        raise

    return len(chunks)


def search_chunks(index_dir, query, limit=10):
    path = Path(index_dir)

    if not index.exists_in(str(path)):
        return []

    ix = index.open_dir(str(path))

    with ix.searcher() as searcher:
        parsed_query = QueryParser(
            "text", ix.schema
        ).parse(query)

        results = searcher.search(parsed_query, limit=limit)

        return [
            {
                "chunk_id": result["chunk_id"],
                "source_file": result["source_file"],
                "page_number": result["page_number"],
                "text": result["text"]
            }
            for result in results
        ]
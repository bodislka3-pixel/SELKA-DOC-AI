
from pathlib import Path

from whoosh import index
from whoosh.fields import Schema, ID, TEXT, NUMERIC
from whoosh.qparser import QueryParser, OrGroup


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
    """Add or update chunks in the Whoosh index."""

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
        try:
            writer.cancel()
        except Exception:
            pass
        raise

    return len(chunks)


def get_indexed_source(index_dir, source_file):
    """Retrieve all indexed chunks belonging to one document."""

    path = Path(index_dir)

    if not index.exists_in(str(path)):
        return []

    ix = index.open_dir(str(path))

    with ix.searcher() as searcher:
        query = QueryParser(
            "source_file",
            ix.schema
        ).parse(source_file)

        results = searcher.search(query, limit=None)

        return [
            {
                "chunk_id": result["chunk_id"],
                "source_file": result["source_file"],
                "page_number": result["page_number"],
                "text": result["text"]
            }
            for result in results
        ]


def replace_indexed_source(index_dir, source_file, chunks):
    """
    Replace one document's indexed chunks in a single Whoosh transaction.

    If the operation fails before commit, cancel the writer.
    """

    for chunk in chunks:
        if chunk["source_file"] != source_file:
            raise ValueError(
                "All chunks must belong to the specified source file."
            )

    ix = initialize_index(index_dir)
    writer = ix.writer()

    try:
        writer.delete_by_term("source_file", source_file)

        for chunk in chunks:
            writer.add_document(
                chunk_id=chunk["chunk_id"],
                source_file=chunk["source_file"],
                page_number=int(chunk["page_number"]),
                text=chunk["text"]
            )

        writer.commit()

    except Exception:
        try:
            writer.cancel()
        except Exception:
            pass
        raise

    return len(chunks)


def search_chunks(index_dir, query, limit=10):
    """Search indexed document chunks."""

    path = Path(index_dir)

    if not index.exists_in(str(path)):
        return []

    ix = index.open_dir(str(path))

    with ix.searcher() as searcher:
        parsed_query = QueryParser(
            "text",
            ix.schema,
            group=OrGroup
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


def delete_indexed_source(index_dir, source_file):
    """Delete all indexed chunks belonging to a source file."""

    path = Path(index_dir)

    if not index.exists_in(str(path)):
        return

    ix = index.open_dir(str(path))
    writer = ix.writer()

    try:
        writer.delete_by_term("source_file", source_file)
        writer.commit()

    except Exception:
        try:
            writer.cancel()
        except Exception:
            pass
        raise

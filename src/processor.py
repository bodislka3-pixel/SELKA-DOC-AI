
from pathlib import Path

from extractor import extract_pdf
from chunker import chunk_pages

from storage import (
    get_file_chunks,
    replace_file_chunks
)

from search_engine import (
    get_indexed_source,
    replace_indexed_source
)


def _restore_previous_state(
    db_path,
    index_dir,
    source_file,
    previous_db_chunks,
    previous_index_chunks
):
    """
    Attempt to restore the previous document state
    in both SQLite and Whoosh.

    Returns a list of restoration errors.
    """

    restoration_errors = []

    # Restore SQLite.
    try:
        replace_file_chunks(
            db_path,
            source_file,
            previous_db_chunks
        )
    except Exception as error:
        restoration_errors.append(
            f"SQLite restoration failed: {error}"
        )

    # Restore Whoosh.
    try:
        replace_indexed_source(
            index_dir,
            source_file,
            previous_index_chunks
        )
    except Exception as error:
        restoration_errors.append(
            f"Whoosh restoration failed: {error}"
        )

    return restoration_errors


def process_pdf(pdf_path, db_path, index_dir):
    """
    Extract, chunk, store, and index a PDF document.

    Existing document data is backed up before replacement.
    If an operation fails, restoration of the previous
    SQLite and Whoosh states is attempted.
    """

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    # Extract and prepare the new document.
    pages = extract_pdf(pdf_path)
    chunks = chunk_pages(pages)

    if not chunks:
        raise ValueError(
            "No text could be extracted from the PDF."
        )

    source_file = pdf_path.name

    # Validate the generated chunks.
    if any(
        chunk["source_file"] != source_file
        for chunk in chunks
    ):
        raise ValueError(
            "Generated chunks contain an unexpected source filename."
        )

    # Snapshot the previous state before changing anything.
    previous_db_chunks = get_file_chunks(
        db_path,
        source_file
    )

    previous_index_chunks = get_indexed_source(
        index_dir,
        source_file
    )

    try:
        # Replace SQLite data in one transaction.
        saved_count = replace_file_chunks(
            db_path,
            source_file,
            chunks
        )

        # Replace Whoosh data in one writer transaction.
        indexed_count = replace_indexed_source(
            index_dir,
            source_file,
            chunks
        )

        # Verify that both systems accepted all chunks.
        if saved_count != len(chunks):
            raise RuntimeError(
                "SQLite saved an unexpected number of chunks."
            )

        if indexed_count != len(chunks):
            raise RuntimeError(
                "Whoosh indexed an unexpected number of chunks."
            )

    except Exception as operation_error:

        # Attempt to restore both previous states.
        restoration_errors = _restore_previous_state(
            db_path=db_path,
            index_dir=index_dir,
            source_file=source_file,
            previous_db_chunks=previous_db_chunks,
            previous_index_chunks=previous_index_chunks
        )

        if restoration_errors:
            details = "; ".join(restoration_errors)

            raise RuntimeError(
                "Document processing failed, and one or more "
                f"restoration operations also failed: {details}"
            ) from operation_error

        raise RuntimeError(
            "Document processing failed. "
            "The previous document state was restored."
        ) from operation_error

    return {
        "source_file": source_file,
        "pages": len(pages),
        "chunks": len(chunks),
        "saved": saved_count,
        "indexed": indexed_count
    }

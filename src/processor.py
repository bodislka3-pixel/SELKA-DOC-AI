
from pathlib import Path

from extractor import extract_pdf
from chunker import chunk_pages
from storage import save_chunks, delete_file_chunks
from search_engine import index_chunks, delete_indexed_source


def process_pdf(pdf_path, db_path, index_dir):
    """Extract, chunk, store, and index a PDF document."""

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {pdf_path}"
        )

    pages = extract_pdf(pdf_path)
    chunks = chunk_pages(pages)

    if not chunks:
        raise ValueError(
            "No text could be extracted from the PDF."
        )

    source_file = pdf_path.name

    # Remove previous versions from both storage systems.
    delete_file_chunks(db_path, source_file)
    delete_indexed_source(index_dir, source_file)

    # Store and index the new version.
    saved_count = save_chunks(db_path, chunks)
    indexed_count = index_chunks(index_dir, chunks)

    return {
        "source_file": source_file,
        "pages": len(pages),
        "chunks": len(chunks),
        "saved": saved_count,
        "indexed": indexed_count
    }

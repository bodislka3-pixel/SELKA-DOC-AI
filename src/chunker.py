from uuid import uuid4


def chunk_pages(pages, chunk_size=500, overlap=50):
    """
    Split extracted PDF pages into overlapping text chunks.

    Each chunk preserves:
    - chunk_id
    - text
    - source_file
    - page_number
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size.")

    chunks = []
    step = chunk_size - overlap

    for page in pages:
        text = page["text"].strip()

        if not text:
            continue

        for start in range(0, len(text), step):
            chunk_text = text[start:start + chunk_size].strip()

            if not chunk_text:
                continue

            chunks.append({
                "chunk_id": str(uuid4()),
                "text": chunk_text,
                "source_file": page["source_file"],
                "page_number": page["page_number"]
            })

    return chunks
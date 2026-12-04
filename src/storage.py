
import sqlite3
from pathlib import Path
from contextlib import closing


def initialize_database(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    text TEXT NOT NULL,
                    source_file TEXT NOT NULL,
                    page_number INTEGER NOT NULL
                )
            """)


def save_chunks(db_path, chunks):
    initialize_database(db_path)

    records = [
        (
            chunk["chunk_id"],
            chunk["text"],
            chunk["source_file"],
            int(chunk["page_number"])
        )
        for chunk in chunks
    ]

    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            connection.executemany("""
                INSERT OR REPLACE INTO chunks
                (chunk_id, text, source_file, page_number)
                VALUES (?, ?, ?, ?)
            """, records)

    return len(records)


def get_chunks(db_path):
    with closing(sqlite3.connect(db_path)) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT chunk_id, text, source_file, page_number
            FROM chunks
            ORDER BY source_file, page_number
        """).fetchall()

    return [dict(row) for row in rows]


def delete_file_chunks(db_path, source_file):
    """Delete all stored chunks belonging to a source file."""

    with closing(sqlite3.connect(db_path)) as connection:
        with connection:
            connection.execute(
                "DELETE FROM chunks WHERE source_file = ?",
                (source_file,)
            )

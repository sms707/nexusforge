"""Document ingestion service — reads files and returns raw text chunks."""

from pathlib import Path
from typing import BinaryIO


def ingest_text(content: str, source: str) -> list[dict]:
    """Split raw text into chunks with metadata."""
    lines = content.split("\n")
    chunks = []
    for i, line in enumerate(lines):
        if line.strip():
            chunks.append({
                "text": line.strip(),
                "source": source,
                "chunk_index": i,
            })
    return chunks


def ingest_file(file: BinaryIO, filename: str) -> list[dict]:
    """Read a file and return chunks."""
    content = file.read().decode("utf-8", errors="replace")
    return ingest_text(content, filename)

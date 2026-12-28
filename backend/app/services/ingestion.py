"""Document ingestion pipeline — reads and chunks documents."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from app.models.document import Document, DocumentChunk, DocumentSource
from app.config import settings


class IngestionService:
    """Ingests documents from various sources and splits into chunks."""

    async def ingest_text(self, title: str, content: str, metadata: dict[str, Any] | None = None) -> Document:
        """Ingest a plain text document."""
        doc = Document(
            title=title,
            source=DocumentSource.TEXT,
            content=content,
            metadata=metadata or {},
        )
        doc.id = self._make_id(title, content)
        return doc

    async def ingest_markdown(self, title: str, content: str, metadata: dict[str, Any] | None = None) -> Document:
        """Ingest a Markdown document."""
        doc = Document(
            title=title,
            source=DocumentSource.MARKDOWN,
            content=content,
            metadata=metadata or {},
        )
        doc.id = self._make_id(title, content)
        return doc

    async def ingest_json(self, title: str, content: str, metadata: dict[str, Any] | None = None) -> Document:
        """Ingest a JSON document."""
        doc = Document(
            title=title,
            source=DocumentSource.JSON,
            content=content,
            metadata=metadata or {},
        )
        doc.id = self._make_id(title, content)
        return doc

    async def ingest_pdf(self, title: str, content: str, metadata: dict[str, Any] | None = None) -> Document:
        """Ingest a PDF document (text extracted by caller)."""
        doc = Document(
            title=title,
            source=DocumentSource.PDF,
            content=content,
            metadata=metadata or {},
        )
        doc.id = self._make_id(title, content)
        return doc

    def chunk_document(self, doc: Document) -> list[DocumentChunk]:
        """Split a document into overlapping chunks."""
        chunks: list[DocumentChunk] = []
        text = doc.content
        chunk_size = settings.CHUNK_SIZE
        overlap = settings.CHUNK_OVERLAP
        stride = chunk_size - overlap

        if not text:
            return chunks

        # Split by paragraphs first for better boundaries
        paragraphs = re.split(r"\n\s*\n", text)
        current_chunk = ""
        chunk_index = 0

        for para in paragraphs:
            if len(current_chunk) + len(para) <= chunk_size:
                current_chunk += ("\n\n" if current_chunk else "") + para
            else:
                if current_chunk:
                    chunks.append(self._make_chunk(doc.id, chunk_index, current_chunk))
                    chunk_index += 1
                    # Overlap: keep last sentences
                    overlap_text = self._get_overlap(current_chunk, overlap)
                    current_chunk = overlap_text + "\n\n" + para if overlap_text else para
                else:
                    # Single paragraph longer than chunk_size — split by sentences
                    for sub_chunk in self._split_long_text(para, chunk_size, overlap):
                        chunks.append(self._make_chunk(doc.id, chunk_index, sub_chunk))
                        chunk_index += 1
                    current_chunk = ""

        if current_chunk:
            chunks.append(self._make_chunk(doc.id, chunk_index, current_chunk))

        doc.chunk_count = len(chunks)
        return chunks

    def _make_chunk(self, doc_id: str, index: int, content: str) -> DocumentChunk:
        return DocumentChunk(
            document_id=doc_id,
            index=index,
            content=content.strip(),
        )

    def _get_overlap(self, text: str, overlap_chars: int) -> str:
        """Get the last `overlap_chars` characters, breaking at a sentence boundary."""
        if len(text) <= overlap_chars:
            return text
        tail = text[-overlap_chars:]
        # Try to break at a sentence end
        sentence_end = re.search(r"[.!?]\s", tail)
        if sentence_end:
            return tail[sentence_end.start() + 1 :]
        return tail

    def _split_long_text(self, text: str, chunk_size: int, overlap: int) -> list[str]:
        """Split a long text without natural paragraph breaks."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        chunks: list[str] = []
        current = ""
        for sentence in sentences:
            if len(current) + len(sentence) <= chunk_size:
                current += (" " if current else "") + sentence
            else:
                if current:
                    chunks.append(current)
                current = sentence
        if current:
            chunks.append(current)
        return chunks

    def _make_id(self, title: str, content: str) -> str:
        raw = f"{title}:{content[:100]}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

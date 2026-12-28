"""Document models for ingestion pipeline."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class DocumentSource(str, Enum):
    """Supported document sources."""

    PDF = "pdf"
    MARKDOWN = "markdown"
    JSON = "json"
    CSV = "csv"
    HTML = "html"
    DOCX = "docx"
    TEXT = "text"
    API = "api"


class Document(BaseModel):
    """A source document to be ingested."""

    id: str = Field(default="")
    title: str
    source: DocumentSource = DocumentSource.TEXT
    content: str = ""
    metadata: dict[str, Any] = Field(default_factory=dict)
    url: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    ingested_at: datetime | None = None
    chunk_count: int = 0
    status: str = "pending"  # pending, processing, compiled, failed


class DocumentChunk(BaseModel):
    """A chunk of a document after splitting."""

    id: str = Field(default="")
    document_id: str
    index: int = 0
    content: str = ""
    embedding: list[float] | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    page: int | None = None
    heading: str | None = None

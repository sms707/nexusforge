"""Query models for the KnowQL-like API."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from .manifest import AnswerShapeType, SourceReference


class QueryRequest(BaseModel):
    """A single-query request to the knowledge engine."""

    query: str
    manifest_ids: list[str] | None = None
    max_results: int = Field(default=10, ge=1, le=50)
    confidence_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    include_sources: bool = True
    include_graph: bool = False


class QueryResult(BaseModel):
    """A single result from a query."""

    answer: str
    shape_type: AnswerShapeType = AnswerShapeType.EXPLANATION
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    entities_used: list[str] = Field(default_factory=list)
    sources: list[SourceReference] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class QueryResponse(BaseModel):
    """The full response to a query."""

    query: str
    results: list[QueryResult] = Field(default_factory=list)
    total_found: int = 0
    processing_time_ms: float = 0.0
    manifest_ids_used: list[str] = Field(default_factory=list)

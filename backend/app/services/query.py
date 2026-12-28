"""KnowQL-like query engine — single-call typed answers with citations."""

from __future__ import annotations

import time
import uuid
from typing import Any

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.config import settings
from app.models.manifest import (
    AnswerShapeType,
    Manifest,
    SourceReference,
)
from app.models.query import QueryRequest, QueryResponse, QueryResult
from app.services.compiler import EmbeddingService


class QueryEngine:
    """Single-query knowledge engine — the KnowQL-like interface."""

    def __init__(self):
        self.embedder = EmbeddingService()
        self._manifests: dict[str, Manifest] = {}

    def register_manifest(self, manifest: Manifest) -> None:
        """Register a compiled manifest for querying."""
        self._manifests[manifest.id] = manifest

    def remove_manifest(self, manifest_id: str) -> None:
        """Remove a manifest from the query engine."""
        self._manifests.pop(manifest_id, None)

    async def query(self, request: QueryRequest) -> QueryResponse:
        """Execute a query against registered manifests."""
        start = time.perf_counter()

        # Filter manifests
        manifests = self._get_manifests(request.manifest_ids)
        if not manifests:
            return QueryResponse(
                query=request.query,
                results=[],
                total_found=0,
                processing_time_ms=0.0,
            )

        # Embed the query
        query_embedding = await self.embedder.embed_text(request.query)

        # Search across all manifests
        all_results: list[tuple[float, str, AnswerShapeType, list[str], list[SourceReference]]] = []

        for manifest in manifests:
            results = self._search_manifest(
                manifest=manifest,
                query_embedding=query_embedding,
                max_results=request.max_results,
                confidence_threshold=request.confidence_threshold,
            )
            all_results.extend(results)

        # Sort by confidence and take top results
        all_results.sort(key=lambda x: x[0], reverse=True)
        top_results = all_results[: request.max_results]

        # Build response
        query_results = [
            QueryResult(
                answer=answer,
                shape_type=shape_type,
                confidence=confidence,
                entities_used=entities,
                sources=sources,
            )
            for confidence, answer, shape_type, entities, sources in top_results
        ]

        elapsed = (time.perf_counter() - start) * 1000

        return QueryResponse(
            query=request.query,
            results=query_results,
            total_found=len(query_results),
            processing_time_ms=round(elapsed, 2),
            manifest_ids_used=[m.id for m in manifests],
        )

    def _get_manifests(self, manifest_ids: list[str] | None) -> list[Manifest]:
        """Get manifests by IDs, or all if None."""
        if manifest_ids:
            return [self._manifests[mid] for mid in manifest_ids if mid in self._manifests]
        return list(self._manifests.values())

    def _search_manifest(
        self,
        manifest: Manifest,
        query_embedding: list[float],
        max_results: int,
        confidence_threshold: float,
    ) -> list[tuple[float, str, AnswerShapeType, list[str], list[SourceReference]]]:
        """Search a single manifest for matching entities and answer shapes."""
        results: list[tuple[float, str, AnswerShapeType, list[str], list[SourceReference]]] = []

        # Search entities by embedding similarity
        for entity in manifest.graph.entities.values():
            if entity.embedding is None:
                continue

            sim = cosine_similarity([query_embedding], [entity.embedding])[0][0]
            if sim < confidence_threshold:
                continue

            answer = f"{entity.name}: {entity.description[:300]}"
            results.append((
                float(sim),
                answer,
                AnswerShapeType.DEFINITION,
                [entity.id],
                entity.sources,
            ))

        # Search answer shapes
        for shape in manifest.graph.answer_shapes:
            # Use shape confidence as a proxy for relevance
            if shape.confidence < confidence_threshold:
                continue

            answer = shape.template
            results.append((
                shape.confidence,
                answer,
                shape.shape_type,
                shape.entities_used,
                shape.sources,
            ))

        # Sort by confidence
        results.sort(key=lambda x: x[0], reverse=True)
        return results[:max_results]

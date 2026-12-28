"""REST API routes for NexusForge."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from app.models.document import Document
from app.models.manifest import Manifest
from app.models.query import QueryRequest, QueryResponse
from app.services.compiler import CompilationService
from app.services.ingestion import IngestionService
from app.services.query import QueryEngine

router = APIRouter(prefix="/api/v1", tags=["nexusforge"])

# In-memory stores (will be replaced with Supabase)
_documents: dict[str, Document] = {}
_manifests: dict[str, Manifest] = {}
_ingestion = IngestionService()
_compiler = CompilationService()
_query_engine = QueryEngine()


@router.get("/health")
async def health() -> dict[str, Any]:
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "NexusForge",
        "version": "0.1.0",
        "documents": len(_documents),
        "manifests": len(_manifests),
    }


@router.post("/documents/ingest")
async def ingest_document(
    title: str,
    content: str,
    source: str = "text",
    metadata: dict[str, Any] | None = None,
) -> Document:
    """Ingest a document into NexusForge."""
    if source == "markdown":
        doc = await _ingestion.ingest_markdown(title, content, metadata)
    elif source == "json":
        doc = await _ingestion.ingest_json(title, content, metadata)
    else:
        doc = await _ingestion.ingest_text(title, content, metadata)

    _documents[doc.id] = doc
    return doc


@router.post("/compile")
async def compile_manifests(
    document_ids: list[str],
    manifest_name: str | None = None,
) -> Manifest:
    """Compile documents into a knowledge manifest."""
    docs = [_documents.get(did) for did in document_ids]
    docs = [d for d in docs if d is not None]

    if not docs:
        raise HTTPException(status_code=404, detail="No documents found")

    manifest = await _compiler.compile(docs, manifest_name)
    _manifests[manifest.id] = manifest
    _query_engine.register_manifest(manifest)

    return manifest


@router.post("/query", response_model=QueryResponse)
async def query_knowledge(request: QueryRequest) -> QueryResponse:
    """Query the knowledge engine (KnowQL-like)."""
    return await _query_engine.query(request)


@router.get("/manifests")
async def list_manifests() -> list[Manifest]:
    """List all compiled manifests."""
    return list(_manifests.values())


@router.get("/manifests/{manifest_id}")
async def get_manifest(manifest_id: str) -> Manifest:
    """Get a specific manifest by ID."""
    manifest = _manifests.get(manifest_id)
    if not manifest:
        raise HTTPException(status_code=404, detail="Manifest not found")
    return manifest


@router.delete("/manifests/{manifest_id}")
async def delete_manifest(manifest_id: str) -> dict[str, str]:
    """Delete a manifest."""
    if manifest_id not in _manifests:
        raise HTTPException(status_code=404, detail="Manifest not found")
    del _manifests[manifest_id]
    _query_engine.remove_manifest(manifest_id)
    return {"status": "deleted", "id": manifest_id}

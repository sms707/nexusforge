"""Query engine."""

from app.models.manifest import Manifest


async def query_manifest(
    manifest: Manifest,
    question: str,
    top_k: int = 5,
) -> dict:
    matching = [
        e for e in manifest.entities
        if any(word in e.name.lower() for word in question.lower().split())
    ][:top_k]

    return {
        "answer": "I found related entities in the manifest.",
        "citations": [e.name for e in matching],
        "confidence": 0.0,
        "sources": [],
    }

"""Query engine — accepts natural language, returns typed answers with citations."""

from app.models.manifest import Manifest


async def query_manifest(
    manifest: Manifest,
    question: str,
    top_k: int = 5,
) -> dict:
    """Query a compiled manifest and return structured answers.

    Args:
        manifest: The compiled knowledge manifest.
        question: Natural language question.
        top_k: Max entities to consider.

    Returns:
        dict with answer, citations, confidence.
    """
    # Placeholder — full implementation in Phase 2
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

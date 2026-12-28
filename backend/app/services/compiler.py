"""Knowledge compilation service — chunks → embeddings → clusters → manifest."""

from app.models.manifest import Entity, Manifest, Relationship


async def compile_to_manifest(chunks: list[dict], title: str = "Untitled") -> Manifest:
    """Compile text chunks into a structured Manifest.

    Steps:
    1. Chunk documents into semantic units
    2. Generate embeddings (via OpenAI)
    3. Cluster related chunks
    4. Extract entities and relationships
    5. Build answer shapes
    """
    # Placeholder — full implementation in Phase 2
    entities = []
    seen: set[str] = set()
    for chunk in chunks:
        text = chunk.get("text", "")
        if text and text not in seen:
            seen.add(text)
            entities.append(Entity(name=text[:60], description=text[:200]))

    return Manifest(
        title=title,
        entities=entities,
        relationships=[],
        answer_shapes=[],
    )

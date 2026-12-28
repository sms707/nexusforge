"""Knowledge compilation service."""

from app.models.manifest import Entity, Manifest


async def compile_to_manifest(chunks: list[dict], title: str = "Untitled") -> Manifest:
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

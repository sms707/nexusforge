"""Knowledge compilation engine — chunk → embed → cluster → graph builder."""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.metrics.pairwise import cosine_similarity

from app.config import settings
from app.models.document import Document, DocumentChunk
from app.models.manifest import (
    AnswerShape,
    AnswerShapeType,
    Entity,
    EntityType,
    KnowledgeGraph,
    Manifest,
    Relationship,
    RelationshipType,
    SourceReference,
)


class EmbeddingService:
    """Generates embeddings via OpenAI API."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = settings.OPENAI_EMBEDDING_MODEL
        self._client = None

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        if not self.api_key:
            # Return random embeddings for development/testing
            return [list(np.random.randn(settings.EMBEDDING_DIMENSION).astype(float)) for _ in texts]

        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=self.api_key)
        response = await client.embeddings.create(model=self.model, input=texts)
        return [item.embedding for item in response.data]

    async def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        results = await self.embed_texts([text])
        return results[0]


class CompilationService:
    """Compiles documents into structured knowledge manifests."""

    def __init__(self):
        self.embedder = EmbeddingService()

    async def compile(self, documents: list[Document], manifest_name: str | None = None) -> Manifest:
        """Compile a list of documents into a knowledge manifest."""
        # Step 1: Chunk all documents
        all_chunks: list[DocumentChunk] = []
        for doc in documents:
            chunks = self._chunk_document(doc)
            all_chunks.extend(chunks)

        # Step 2: Generate embeddings for all chunks
        chunk_texts = [c.content for c in all_chunks]
        embeddings = await self.embedder.embed_texts(chunk_texts)

        for chunk, emb in zip(all_chunks, embeddings):
            chunk.embedding = emb

        # Step 3: Cluster chunks by semantic similarity
        clusters = self._cluster_chunks(all_chunks, embeddings)

        # Step 4: Build entities from clusters
        entities = self._build_entities(clusters, all_chunks)

        # Step 5: Build relationships between entities
        relationships = self._build_relationships(entities, embeddings, all_chunks)

        # Step 6: Build answer shapes
        answer_shapes = self._build_answer_shapes(entities, relationships)

        # Step 7: Assemble manifest
        manifest = Manifest(
            id=str(uuid.uuid4()),
            name=manifest_name or f"Manifest {len(documents)} docs",
            source_documents=[d.id for d in documents],
            graph=KnowledgeGraph(
                entities={e.id: e for e in entities},
                relationships=relationships,
                answer_shapes=answer_shapes,
            ),
        )

        return manifest

    def _chunk_document(self, doc: Document) -> list[DocumentChunk]:
        """Split a document into chunks."""
        from app.services.ingestion import IngestionService

        ingester = IngestionService()
        return ingester.chunk_document(doc)

    def _cluster_chunks(
        self, chunks: list[DocumentChunk], embeddings: list[list[float]]
    ) -> dict[int, list[int]]:
        """Cluster chunks by semantic similarity using DBSCAN."""
        if len(chunks) < settings.MIN_CLUSTER_SIZE:
            # Too few chunks — each is its own cluster
            return {i: [i] for i in range(len(chunks))}

        emb_array = np.array(embeddings)
        clustering = DBSCAN(
            eps=0.5,
            min_samples=settings.MIN_CLUSTER_SIZE,
            metric="cosine",
        ).fit(emb_array)

        clusters: dict[int, list[int]] = {}
        for i, label in enumerate(clustering.labels_):
            if label == -1:
                # Noise — each chunk is its own cluster
                clusters.setdefault(i, []).append(i)
            else:
                clusters.setdefault(int(label), []).append(i)

        return clusters

    def _build_entities(
        self, clusters: dict[int, list[int]], chunks: list[DocumentChunk]
    ) -> list[Entity]:
        """Build entities from chunk clusters."""
        entities: list[Entity] = []

        for cluster_id, chunk_indices in clusters.items():
            cluster_chunks = [chunks[i] for i in chunk_indices]
            combined_text = " ".join(c.content for c in cluster_chunks)

            # Generate entity name from first chunk's first line
            first_line = cluster_chunks[0].content.split("\n")[0][:80]

            sources = [
                SourceReference(
                    document_id=c.document_id,
                    chunk_id=c.id,
                    snippet=c.content[:200],
                )
                for c in cluster_chunks[:3]
            ]

            entity = Entity(
                id=str(uuid.uuid4()),
                name=first_line.strip().rstrip("."),
                type=EntityType.CONCEPT,
                description=combined_text[:500],
                sources=sources,
                confidence=min(1.0, len(cluster_chunks) / 10),
                embedding=cluster_chunks[0].embedding,
            )
            entities.append(entity)

        return entities

    def _build_relationships(
        self,
        entities: list[Entity],
        embeddings: list[list[float]],
        chunks: list[DocumentChunk],
    ) -> list[Relationship]:
        """Build relationships between entities based on embedding similarity."""
        relationships: list[Relationship] = []
        if len(entities) < 2:
            return relationships

        for i, ent_a in enumerate(entities):
            for j, ent_b in enumerate(entities):
                if j <= i:
                    continue
                if ent_a.embedding is None or ent_b.embedding is None:
                    continue

                sim = cosine_similarity([ent_a.embedding], [ent_b.embedding])[0][0]
                if sim >= settings.SIMILARITY_THRESHOLD:
                    rel = Relationship(
                        id=str(uuid.uuid4()),
                        source_id=ent_a.id,
                        target_id=ent_b.id,
                        type=RelationshipType.RELATES_TO,
                        label=f"related (sim={sim:.2f})",
                        confidence=float(sim),
                    )
                    relationships.append(rel)

        return relationships

    def _build_answer_shapes(
        self, entities: list[Entity], relationships: list[Relationship]
    ) -> list[AnswerShape]:
        """Build answer shape templates from the knowledge graph."""
        shapes: list[AnswerShape] = []

        # Create a definition shape for each entity
        for entity in entities:
            shape = AnswerShape(
                id=str(uuid.uuid4()),
                question_pattern=f"What is {entity.name}?",
                shape_type=AnswerShapeType.DEFINITION,
                entities_used=[entity.id],
                template=f"{entity.name}: {entity.description[:200]}",
                confidence=entity.confidence,
            )
            shapes.append(shape)

        # Create explanation shapes for related entity pairs
        for rel in relationships[:10]:
            source_entity = next((e for e in entities if e.id == rel.source_id), None)
            target_entity = next((e for e in entities if e.id == rel.target_id), None)
            if source_entity and target_entity:
                shape = AnswerShape(
                    id=str(uuid.uuid4()),
                    question_pattern=f"How does {source_entity.name} relate to {target_entity.name}?",
                    shape_type=AnswerShapeType.EXPLANATION,
                    entities_used=[source_entity.id, target_entity.id],
                    template=f"{source_entity.name} is related to {target_entity.name} (confidence: {rel.confidence:.2f})",
                    confidence=rel.confidence,
                )
                shapes.append(shape)

        return shapes

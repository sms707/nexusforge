"""Knowledge Manifest models — the core data structures."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class EntityType(str, Enum):
    """Types of entities in a knowledge manifest."""

    CONCEPT = "concept"
    PERSON = "person"
    ORGANIZATION = "organization"
    PRODUCT = "product"
    EVENT = "event"
    LOCATION = "location"
    DOCUMENT = "document"
    CODE = "code"
    METRIC = "metric"
    CUSTOM = "custom"


class RelationshipType(str, Enum):
    """Types of relationships between entities."""

    IS_A = "is_a"
    PART_OF = "part_of"
    DEPENDS_ON = "depends_on"
    RELATES_TO = "relates_to"
    CAUSES = "causes"
    CONTRADICTS = "contradicts"
    SUPPORTS = "supports"
    EXAMPLE_OF = "example_of"
    DEFINED_BY = "defined_by"
    CUSTOM = "custom"


class AnswerShapeType(str, Enum):
    """Shapes an answer can take."""

    EXPLANATION = "explanation"
    LIST = "list"
    COMPARISON = "comparison"
    PROCEDURE = "procedure"
    DEFINITION = "definition"
    CODE_BLOCK = "code_block"
    METRIC = "metric"
    TABLE = "table"
    CUSTOM = "custom"


class SourceReference(BaseModel):
    """Reference to a source document or chunk."""

    document_id: str
    chunk_id: str | None = None
    title: str = ""
    url: str | None = None
    page: int | None = None
    snippet: str = ""
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class Entity(BaseModel):
    """A knowledge entity extracted from documents."""

    id: str = Field(default="")
    name: str
    type: EntityType = EntityType.CONCEPT
    aliases: list[str] = Field(default_factory=list)
    description: str = ""
    properties: dict[str, Any] = Field(default_factory=dict)
    sources: list[SourceReference] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    embedding: list[float] | None = None


class Relationship(BaseModel):
    """A typed relationship between two entities."""

    id: str = Field(default="")
    source_id: str
    target_id: str
    type: RelationshipType = RelationshipType.RELATES_TO
    label: str = ""
    description: str = ""
    properties: dict[str, Any] = Field(default_factory=dict)
    sources: list[SourceReference] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class AnswerShape(BaseModel):
    """Template for how to answer a type of question."""

    id: str = Field(default="")
    question_pattern: str = ""
    shape_type: AnswerShapeType = AnswerShapeType.EXPLANATION
    entities_used: list[str] = Field(default_factory=list)
    template: str = ""
    examples: list[str] = Field(default_factory=list)
    sources: list[SourceReference] = Field(default_factory=list)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)


class KnowledgeGraph(BaseModel):
    """A compiled knowledge graph from one or more manifests."""

    entities: dict[str, Entity] = Field(default_factory=dict)
    relationships: list[Relationship] = Field(default_factory=list)
    answer_shapes: list[AnswerShape] = Field(default_factory=list)


class Manifest(BaseModel):
    """A complete knowledge manifest — the core output of NexusForge."""

    id: str = Field(default="")
    name: str
    version: str = "0.1.0"
    description: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    source_documents: list[str] = Field(default_factory=list)
    graph: KnowledgeGraph = Field(default_factory=KnowledgeGraph)
    metadata: dict[str, Any] = Field(default_factory=dict)

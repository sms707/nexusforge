from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class Entity(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    entity_type: str = "concept"
    properties: dict = {}
    description: str = ""


class Relationship(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    source_id: str
    target_id: str
    relation_type: str
    properties: dict = {}


class AnswerShape(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    query_pattern: str
    response_template: str
    entities: list[str] = []


class Manifest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str = ""
    entities: list[Entity] = []
    relationships: list[Relationship] = []
    answer_shapes: list[AnswerShape] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1

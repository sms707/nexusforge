"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """NexusForge configuration loaded from environment variables."""

    # App
    APP_NAME: str = "NexusForge"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "info"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Supabase (PostgreSQL + pgvector)
    SUPABASE_URL: str = ""
    SUPABASE_SERVICE_KEY: str = ""

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_LLM_MODEL: str = "gpt-4o-mini"

    # Redis / Celery
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Chunking
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    # Embedding
    EMBEDDING_DIMENSION: int = 1536

    # Clustering
    SIMILARITY_THRESHOLD: float = 0.75
    MIN_CLUSTER_SIZE: int = 3

    # Query
    MAX_RESULTS: int = 10
    CONFIDENCE_THRESHOLD: float = 0.5

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()

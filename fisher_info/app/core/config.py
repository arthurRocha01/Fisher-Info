from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # ── API Configuration ──────────────────────────────────────
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 1
    API_RELOAD: bool = False
    API_LOG_LEVEL: str = "info"

    # ── OpenAI ─────────────────────────────────────────────────
    OPENAI_API_KEY: str
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_EMBEDDING_DIMENSIONS: int = 1536
    OPENAI_MAX_RETRIES: int = 3
    OPENAI_TIMEOUT: int = 30

    # ── Redis ──────────────────────────────────────────────────
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    # ── Qdrant ─────────────────────────────────────────────────
    QDRANT_HOST: str = "127.0.0.1"
    QDRANT_PORT: int = 6333
    QDRANT_GRPC_PORT: int = 6334
    QDRANT_COLLECTION_NAME: str = "fisher_info"
    QDRANT_VECTOR_SIZE: int = 1536

    # ── Chunking ───────────────────────────────────────────────
    PARENT_CHUNK_SIZE: int = 800
    PARENT_CHUNK_OVERLAP: int = 110
    CHILD_CHUNK_SIZE: int = 250
    CHILD_CHUNK_OVERLAP: int = 40
    MAX_TOKENS_PER_DOCUMENT: int = 100000

    # ── Retrieval ──────────────────────────────────────────────
    TOP_K_INITIAL: int = 15
    TOP_K_FINAL: int = 3
    HYBRID_SEARCH_ALPHA: float = 0.5
    RERANKER_ENABLED: bool = True
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    RERANKER_USE_LOCAL: bool = True

    # ── BM25 ───────────────────────────────────────────────────
    BM25_K1: float = 1.5
    BM25_B: float = 0.75

    # ── Cache ──────────────────────────────────────────────────
    EMBEDDING_CACHE_ENABLED: bool = True
    EMBEDDING_CACHE_TTL: int = 86400
    EMBEDDING_CACHE_MAX_SIZE: int = 1000

    # ── Performance ────────────────────────────────────────────
    BATCH_SIZE_EMBEDDINGS: int = 10
    BATCH_SIZE_QDRANT: int = 100
    MAX_CONCURRENT_REQUESTS: int = 5
    REQUEST_TIMEOUT: int = 600

    # ── Security ───────────────────────────────────────────────
    ALLOWED_FILE_TYPES: str = ".pdf,.txt,.docx,.md,.html"
    MAX_FILE_SIZE_MB: int = 50
    ENABLE_CORS: bool = True
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # ── Logging ────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: str = "/var/log/fisher_info/fisher_info.log"

    # ── Monitoring ──────────────────────────────────────────────
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    HEALTH_CHECK_ENABLED: bool = True

    @property
    def redis_url(self):
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    @property
    def qdrant_url(self):
        return f"http://{self.QDRANT_HOST}:{self.QDRANT_PORT}"

    @property
    def allowed_file_types_list(self):
        return [ext.strip() for ext in self.ALLOWED_FILE_TYPES.split(",")]

    @property
    def cors_origins_list(self):
        return [cor.strip() for cor in self.CORS_ORIGINS.split(",")]


@lru_cache()
def get_settings() -> Settings:
    return Settings() # type: ignore[call-arg]
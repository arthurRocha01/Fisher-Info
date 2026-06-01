"""Testes para o módulo de configuração — cobertura total do .env."""

import pytest
from fisher_info.app.core.config import Settings, get_settings


def _with_key(monkeypatch):
    """Helper: seta OPENAI_API_KEY para testes que precisam."""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")


class TestSettingsAPI:
    """Testes para seção API Configuration."""

    def test_api_host_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().API_HOST == "0.0.0.0"

    def test_api_host_custom(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("API_HOST", "127.0.0.1")
        assert Settings().API_HOST == "127.0.0.1"

    def test_api_port_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().API_PORT == 8000

    def test_api_workers_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().API_WORKERS == 1

    def test_api_reload_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().API_RELOAD is False

    def test_api_reload_enabled(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("API_RELOAD", "true")
        assert Settings().API_RELOAD is True

    def test_api_log_level_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().API_LOG_LEVEL == "info"


class TestSettingsOpenAI:
    """Testes para seção OpenAI."""

    def test_openai_api_key_loaded(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().OPENAI_API_KEY == "sk-test"

    def test_openai_embedding_model_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().OPENAI_EMBEDDING_MODEL == "text-embedding-3-small"

    def test_openai_embedding_model_custom(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-large")
        assert Settings().OPENAI_EMBEDDING_MODEL == "text-embedding-3-large"

    def test_openai_embedding_dimensions_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().OPENAI_EMBEDDING_DIMENSIONS == 1536

    def test_openai_max_retries_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().OPENAI_MAX_RETRIES == 3

    def test_openai_timeout_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().OPENAI_TIMEOUT == 180


class TestSettingsRedis:
    """Testes para seção Redis."""

    def test_redis_host_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().REDIS_HOST == "127.0.0.1"

    def test_redis_port_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().REDIS_PORT == 6379

    def test_redis_db_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().REDIS_DB == 0

    def test_redis_builds_url_without_password(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().redis_url == "redis://127.0.0.1:6379/0"

    def test_redis_builds_url_with_password(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("REDIS_PASSWORD", "secret123")
        assert Settings().redis_url == "redis://:secret123@127.0.0.1:6379/0"

    def test_redis_builds_url_custom(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("REDIS_HOST", "192.168.1.100")
        monkeypatch.setenv("REDIS_PORT", "6380")
        monkeypatch.setenv("REDIS_DB", "2")
        assert Settings().redis_url == "redis://192.168.1.100:6380/2"


class TestSettingsQdrant:
    """Testes para seção Qdrant."""

    def test_qdrant_host_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().QDRANT_HOST == "127.0.0.1"

    def test_qdrant_port_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().QDRANT_PORT == 6333

    def test_qdrant_grpc_port_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().QDRANT_GRPC_PORT == 6334

    def test_qdrant_collection_name_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().QDRANT_COLLECTION_NAME == "fisher_info"

    def test_qdrant_collection_name_custom(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("QDRANT_COLLECTION_NAME", "documentos")
        assert Settings().QDRANT_COLLECTION_NAME == "documentos"

    def test_qdrant_vector_size_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().QDRANT_VECTOR_SIZE == 1536


class TestSettingsChunking:
    """Testes para seção Chunking."""

    def test_parent_chunk_size_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().PARENT_CHUNK_SIZE == 800

    def test_parent_chunk_overlap_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().PARENT_CHUNK_OVERLAP == 110

    def test_child_chunk_size_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().CHILD_CHUNK_SIZE == 250

    def test_child_chunk_overlap_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().CHILD_CHUNK_OVERLAP == 40

    def test_max_tokens_per_document_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().MAX_TOKENS_PER_DOCUMENT == 100000


class TestSettingsRetrieval:
    """Testes para seção Retrieval."""

    def test_top_k_initial_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().TOP_K_INITIAL == 15

    def test_top_k_final_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().TOP_K_FINAL == 3

    def test_hybrid_search_alpha_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().HYBRID_SEARCH_ALPHA == 0.5

    def test_reranker_enabled_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().RERANKER_ENABLED is True

    def test_reranker_model_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().RERANKER_MODEL == "cross-encoder/ms-marco-MiniLM-L-6-v2"

    def test_reranker_use_local_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().RERANKER_USE_LOCAL is True


class TestSettingsBM25:
    """Testes para seção BM25."""

    def test_bm25_k1_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().BM25_K1 == 1.5

    def test_bm25_b_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().BM25_B == 0.75


class TestSettingsCache:
    """Testes para seção Cache."""

    def test_embedding_cache_enabled_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().EMBEDDING_CACHE_ENABLED is True

    def test_embedding_cache_ttl_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().EMBEDDING_CACHE_TTL == 86400

    def test_embedding_cache_max_size_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().EMBEDDING_CACHE_MAX_SIZE == 1000


class TestSettingsPerformance:
    """Testes para seção Performance."""

    def test_batch_size_embeddings_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().BATCH_SIZE_EMBEDDINGS == 10

    def test_batch_size_qdrant_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().BATCH_SIZE_QDRANT == 100

    def test_max_concurrent_requests_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().MAX_CONCURRENT_REQUESTS == 5

    def test_request_timeout_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().REQUEST_TIMEOUT == 600


class TestSettingsSecurity:
    """Testes para seção Security."""

    def test_allowed_file_types_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert ".pdf" in Settings().ALLOWED_FILE_TYPES
        assert ".txt" in Settings().ALLOWED_FILE_TYPES

    def test_allowed_file_types_list_property(self, monkeypatch):
        _with_key(monkeypatch)
        types = Settings().allowed_file_types_list
        assert ".pdf" in types
        assert ".txt" in types
        assert ".md" in types
        assert ".docx" in types
        assert ".html" in types
        assert len(types) == 5

    def test_max_file_size_mb_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().MAX_FILE_SIZE_MB == 50

    def test_enable_cors_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().ENABLE_CORS is True

    def test_cors_origins_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert "localhost:3000" in Settings().CORS_ORIGINS

    def test_cors_origins_list_property(self, monkeypatch):
        _with_key(monkeypatch)
        origins = Settings().cors_origins_list
        assert "http://localhost:3000" in origins
        assert len(origins) == 2


class TestSettingsLogging:
    """Testes para seção Logging."""

    def test_log_level_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().LOG_LEVEL == "INFO"

    def test_log_level_custom(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")
        assert Settings().LOG_LEVEL == "DEBUG"

    def test_log_format_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().LOG_FORMAT == "json"

    def test_log_file_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert "fisher_info.log" in Settings().LOG_FILE


class TestSettingsMonitoring:
    """Testes para seção Monitoring."""

    def test_enable_metrics_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().ENABLE_METRICS is True

    def test_metrics_port_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().METRICS_PORT == 9090

    def test_health_check_enabled_default(self, monkeypatch):
        _with_key(monkeypatch)
        assert Settings().HEALTH_CHECK_ENABLED is True


class TestSettingsSingleton:
    """Testes para singleton get_settings()."""

    def test_get_settings_returns_singleton(self, monkeypatch):
        _with_key(monkeypatch)
        s1 = get_settings()
        s2 = get_settings()
        assert s1 is s2

    def test_get_settings_clear_cache_works(self, monkeypatch):
        _with_key(monkeypatch)
        s1 = get_settings()
        get_settings.cache_clear()
        s2 = get_settings()
        assert s1 is not s2


class TestSettingsComputedProperties:
    """Testes para propriedades computadas."""

    def test_redis_url_with_password(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("REDIS_PASSWORD", "senha@123")
        monkeypatch.setenv("REDIS_HOST", "redis.example.com")
        settings = Settings()
        assert "senha@123" in settings.redis_url
        assert "redis.example.com" in settings.redis_url

    def test_qdrant_url_custom_host_port(self, monkeypatch):
        _with_key(monkeypatch)
        monkeypatch.setenv("QDRANT_HOST", "10.0.0.1")
        monkeypatch.setenv("QDRANT_PORT", "6335")
        assert Settings().qdrant_url == "http://10.0.0.1:6335"

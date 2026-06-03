import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fisher_info.app.db.redis import RedisClient

class TestRedisClient:
    def test_init_creation_connection(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        client = RedisClient(redis_url="redis://localhost:6379/0")

        mock_redis.assert_called_once_with("redis://localhost:6379/0")
        assert client._client is not None

    def test_check_hash_exists_returns_true(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value
        mock_instance.exists.return_value = 1

        client = RedisClient(redis_url="redis://localhost:6379/0")
        result = client.check_hash("abc123")

        mock_instance.exists.assert_called_once_with("hash:abc123")
        assert result is True

    def test_store_hash(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value
        mock_instance.existis.return_value = True

        client = RedisClient(redis_url="redis://localhost:6379/0")
        result = client.store_hash("abc123", "doc_001")

        mock_instance.set.assert_called_once_with("hash:abc123", "doc_001")
        assert result is True

    def test_store_parent_chunk(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value
        mock_instance.set.return_value = True

        parent_data = {"chunk_id": "parent_doc_001", "text": "text of chunk"}

        client = RedisClient(redis_url="redis://localhost:6379/0")
        result = client.store_parent("parent_doc_001", parent_data)

        mock_instance.set.assert_called_once()
        args = mock_instance.set.call_args[0]
        assert args[0] == "parent:parent_doc_001"
        assert "text of chunk" in args[1]

    def test_get_parent_chunk_found(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value
        mock_instance.get.return_value = None

        client = RedisClient(redis_url="redis://localhost:6379/0")
        result = client.get_parent("parent_47893274")

        assert result is None

    def test_store_document_id(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value
        mock_instance.set.return_value = True

        client = RedisClient(redis_url="redis://localhost:6379/0")
        result = client.store_document_id("doc_2938743", "abc123")

        mock_instance.set.assert_called_once_with("doc:doc_2938743", "abc123")
        assert result is True

    def test_delete_parent(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value
        mock_instance.delete_return_value = 1

        client = RedisClient(redis_url="redis://localhost:6379/0")
        result = client.delete_parent("parent_001")

        mock_instance.delete.assert_called_once_with("parent:parent_001")
        assert result is True

    def test_closed_connection(self, mocker):
        mock_redis = mocker.patch("fisher_info.app.db.redis.redis.from_url")
        mock_instance = mock_redis.return_value

        client = RedisClient(redis_url="redis://localhost6379/0")
        client.close()

        mock_instance.close.asset_called_once()

        
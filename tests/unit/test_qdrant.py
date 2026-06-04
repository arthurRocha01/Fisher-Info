"""Testes para o wrapper Qdrant."""

import pytest
from fisher_info.app.db.qdrant import QdrantClient


class TestQdrantClient:
    """Testes para QdrantClient."""

    def test_init_creates_client(self, mocker):
        """Deve criar cliente Qdrant com a URL fornecida."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        client = QdrantClient(qdrant_url="http://localhost:6333")
        mock_qdrant_lib.assert_called_once_with(url="http://localhost:6333", prefer_grpc=False)
        assert client._client is not None

    def test_ensure_collection_creates_if_not_exists(self, mocker):
        """Deve criar collection se não existir."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value
        mock_instance.collection_exists.return_value = False

        client = QdrantClient(qdrant_url="http://localhost:6333")
        client.ensure_collection("test_collection", vector_size=512)

        mock_instance.collection_exists.assert_called_once_with("test_collection")
        mock_instance.create_collection.assert_called_once()
        args = mock_instance.create_collection.call_args[1]
        assert args["collection_name"] == "test_collection"
        assert args["vectors_config"].size == 512

    def test_ensure_collection_skips_if_exists(self, mocker):
        """Não deve criar collection se já existir."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value
        mock_instance.collection_exists.return_value = True

        client = QdrantClient(qdrant_url="http://localhost:6333")
        client.ensure_collection("test_collection")

        mock_instance.create_collection.assert_not_called()

    def test_upsert_points(self, mocker):
        """Deve fazer upsert de pontos em lote."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value

        points = [
            {"id": "child_001", "vector": [0.1, 0.2], "payload": {"text": "chunk 1"}},
            {"id": "child_002", "vector": [0.3, 0.4], "payload": {"text": "chunk 2"}},
        ]

        client = QdrantClient(qdrant_url="http://localhost:6333")
        client.upsert_points("test_collection", points)

        mock_instance.upsert.assert_called_once()
        args = mock_instance.upsert.call_args[1]
        assert args["collection_name"] == "test_collection"
        assert len(args["points"]) == 2

    def test_search_similar_returns_results(self, mocker):
        """Deve buscar pontos similares e retornar lista formatada."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value

        mock_response = mocker.Mock()
        mock_point_1 = mocker.Mock(id="child_001", score=0.95)
        mock_point_1.payload = {"text": "resultado 1"}
        mock_point_2 = mocker.Mock(id="child_002", score=0.80)
        mock_point_2.payload = {"text": "resultado 2"}
        mock_response.points = [mock_point_1, mock_point_2]
        mock_instance.query_points.return_value = mock_response

        client = QdrantClient(qdrant_url="http://localhost:6333")
        results = client.search_similar(
            collection_name="test_collection",
            vector=[0.1, 0.2],
            top_k=2,
        )

        assert len(results) == 2
        assert results[0]["id"] == "child_001"
        assert results[0]["score"] == 0.95
        assert results[1]["score"] == 0.80

    def test_search_similar_calls_query_points(self, mocker):
        """Deve chamar query_points com os parâmetros corretos."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value
        mock_response = mocker.Mock()
        mock_response.points = []
        mock_instance.query_points.return_value = mock_response

        client = QdrantClient(qdrant_url="http://localhost:6333")
        results = client.search_similar(
            collection_name="test_collection",
            vector=[0.1, 0.2],
            top_k=5,
        )

        mock_instance.query_points.assert_called_once()
        args = mock_instance.query_points.call_args[1]
        assert args["collection_name"] == "test_collection"
        assert args["query"] == [0.1, 0.2]
        assert args["limit"] == 5

    def test_delete_points(self, mocker):
        """Deve deletar pontos por IDs."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value

        client = QdrantClient(qdrant_url="http://localhost:6333")
        client.delete_points("test_collection", ["child_001", "child_002"])

        mock_instance.delete.assert_called_once()
        args = mock_instance.delete.call_args[1]
        assert args["collection_name"] == "test_collection"
        assert args["points_selector"] is not None

    def test_count_points(self, mocker):
        """Deve contar pontos na collection."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value
        mock_instance.count.return_value = mocker.Mock(count=42)

        client = QdrantClient(qdrant_url="http://localhost:6333")
        count = client.count_points("test_collection")

        assert count == 42

    def test_close_connection(self, mocker):
        """Deve fechar a conexão Qdrant."""
        mock_qdrant_lib = mocker.patch("fisher_info.app.db.qdrant.qdrant_client.QdrantClient")
        mock_instance = mock_qdrant_lib.return_value

        client = QdrantClient(qdrant_url="http://localhost:6333")
        client.close()

        mock_instance.close.assert_called_once()

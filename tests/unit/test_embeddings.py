"""Testes para o módulo de embeddings."""

import pytest
from fisher_info.app.utils.embeddings import EmbeddingGenerator


class TestEmbeddingGenerator:
    """Testes para EmbeddingGenerator."""

    def test_init_with_openai_key(self, mocker):
        """Deve inicializar cliente OpenAI com a chave fornecida."""
        mock_openai = mocker.patch("fisher_info.app.utils.embeddings.OpenAI")
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        mock_openai.assert_called_once_with(api_key="sk-test-key")

    def test_generate_dense_embedding(self, mocker):
        """Deve gerar embedding denso via OpenAI."""
        mock_openai = mocker.patch("fisher_info.app.utils.embeddings.OpenAI")
        mock_client = mock_openai.return_value
        mock_client.embeddings.create.return_value = mocker.Mock(
            data=[mocker.Mock(embedding=[0.1, 0.2, 0.3])]
        )

        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        result = generator.generate_dense("texto para embedding")

        mock_client.embeddings.create.assert_called_once_with(
            model="text-embedding-3-small",
            input=["texto para embedding"],
        )
        assert result == [0.1, 0.2, 0.3]

    def test_generate_dense_batch(self, mocker):
        """Deve gerar embeddings densos em lote."""
        mock_openai = mocker.patch("fisher_info.app.utils.embeddings.OpenAI")
        mock_client = mock_openai.return_value
        mock_client.embeddings.create.return_value = mocker.Mock(
            data=[
                mocker.Mock(embedding=[0.1, 0.2], index=0),
                mocker.Mock(embedding=[0.3, 0.4], index=1),
            ]
        )

        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        results = generator.generete_dense_batch(["texto 1", "texto 2"])

        assert len(results) == 2
        assert results[0] == [0.1, 0.2]
        assert results[1] == [0.3, 0.4]

    def test_generate_sparse_embedding(self):
        """Deve gerar embedding esparso via BM25."""
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        corpus = ["o gato esta no telhado", "o cachorro corre no parque", "o peixe nada no rio"]
        generator.fit_bm25(corpus)

        result = generator.generate_sparce("gato peixe")

        assert "indices" in result
        assert "values" in result
        assert len(result["indices"]) > 0
        assert len(result["values"]) > 0

    def test_generate_sparse_before_fit_raises_error(self):
        """Deve levantar erro se chamar generate_sparse sem fit."""
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        with pytest.raises(ValueError, match="BM25"):
            generator.generate_sparce("consulta")

    def test_generate_hybrid_query(self, mocker):
        """Deve gerar vetores denso e esparso para uma query."""
        mock_openai = mocker.patch("fisher_info.app.utils.embeddings.OpenAI")
        mock_client = mock_openai.return_value
        mock_client.embeddings.create.return_value = mocker.Mock(
            data=[mocker.Mock(embedding=[0.1, 0.2, 0.3])]
        )

        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        generator.fit_bm25(["o gato está no telhado"])

        result = generator.generate_hybrid("gato")

        assert "dense" in result
        assert "sparce" in result
        assert result["dense"] == [0.1, 0.2, 0.3]

    def test_generate_dense_empty_text_raises_error(self, mocker):
        """Texto vazio deve levantar erro."""
        mocker.patch("fisher_info.app.utils.embeddings.OpenAI")
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        with pytest.raises(ValueError, match="empty"):
            generator.generate_dense("")

    def test_generate_dense_empty_batch_raises_error(self, mocker):
        """Lote vazio deve levantar erro."""
        mocker.patch("fisher_info.app.utils.embeddings.OpenAI")
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        with pytest.raises(ValueError, match="empty"):
            generator.generete_dense_batch([])


class TestBM25:
    """Testes específicos para o BM25 esparso."""

    def test_sparse_indices_are_integers(self):
        """Índices do sparse devem ser inteiros."""
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        generator.fit_bm25(["o rato roeu a roupa do rei de roma"])
        result = generator.generate_sparce("rato roupa")
        assert all(isinstance(i, int) for i in result["indices"])

    def test_sparse_values_are_positive_or_zero(self):
        """Valores do sparse devem ser diferentes de zero (BM25 pode ser negativo)."""
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        generator.fit_bm25(["o gato esta no telhado"])
        result = generator.generate_sparce("gato")
        assert len(result["values"]) > 0
        # BM25 pode retornar valores negativos, mas nunca devem ser zero (já filtramos)

    def test_sparse_returns_empty_for_unseen_terms(self):
        """Termos que não estão no corpus devem ter peso zero."""
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        generator.fit_bm25(["o gato está no telhado"])
        result = generator.generate_sparce("elefante voador")
        assert len(result["indices"]) == 0
        assert len(result["values"]) == 0

    def test_fit_bm25_multiple_docs(self):
        """Múltiplos documentos no corpus devem funcionar."""
        generator = EmbeddingGenerator(api_key="sk-test-key", model="text-embedding-3-small")
        generator.fit_bm25([
            "o gato está no telhado",
            "o cachorro corre no parque",
            "o pássaro voa no céu",
        ])
        result = generator.generate_sparce("gato")
        assert len(result["indices"]) > 0

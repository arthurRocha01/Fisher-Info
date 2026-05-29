"""Testes funcionais para QueryResponse schema."""

import pytest
from pydantic import ValidationError

from fisher_info.app.models.schemas import QueryResponse, RetrievedContext


def test_create_valid_query_response():
    """Testa criação de QueryResponse válido."""
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Paris é a capital da França...",
        relevance_score=0.95,
        metadata={"source": "wikipedia", "language": "pt"},
        chunk_type="parent"
    )
    
    response = QueryResponse(
        query="qual é a capital da frança?",
        contexts=[context],
        total_results=15,
        processing_time_ms=245.7,
        search_type="hybrid"
    )
    
    assert response.query == "qual é a capital da frança?"
    assert len(response.contexts) == 1
    assert response.contexts[0].document_id == "doc_123"
    assert response.contexts[0].relevance_score == 0.95
    assert response.total_results == 15
    assert response.processing_time_ms == 245.7
    assert response.search_type == "hybrid"


def test_create_query_response_with_multiple_contexts():
    """Testa criação de QueryResponse com múltiplos contextos."""
    contexts = [
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Paris é a capital da França...",
            relevance_score=0.95,
            chunk_type="parent"
        ),
        RetrievedContext(
            document_id="doc_456",
            parent_id="parent_doc_456_001",
            text="França é um país da Europa...",
            relevance_score=0.87,
            chunk_type="child"
        )
    ]
    
    response = QueryResponse(
        query="sobre a frança",
        contexts=contexts,
        total_results=25,
        processing_time_ms=320.1,
        search_type="vector"
    )
    
    assert response.query == "sobre a frança"
    assert len(response.contexts) == 2
    assert response.contexts[0].relevance_score == 0.95
    assert response.contexts[1].relevance_score == 0.87
    assert response.total_results == 25
    assert response.search_type == "vector"


def test_query_response_validation_empty_query():
    """Testa validação de query vazia."""
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.8
    )
    
    with pytest.raises(ValidationError) as exc_info:
        QueryResponse(
            query="",
            contexts=[context],
            total_results=10,
            processing_time_ms=100.0
        )
    
    assert "Query não pode ser vazia" in str(exc_info.value)


def test_query_response_validation_empty_contexts():
    """Testa validação de contexts vazio."""
    with pytest.raises(ValidationError) as exc_info:
        QueryResponse(
            query="test query",
            contexts=[],
            total_results=10,
            processing_time_ms=100.0
        )
    
    assert "contexts não pode ser vazio" in str(exc_info.value)


def test_query_response_validation_total_results_inconsistent():
    """Testa validação de total_results inconsistente."""
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.8
    )
    
    with pytest.raises(ValidationError) as exc_info:
        QueryResponse(
            query="test query",
            contexts=[context, context],  # 2 contextos
            total_results=1,  # total_results < len(contexts)
            processing_time_ms=100.0
        )
    
    assert "total_results não pode ser menor que o número de contexts retornados" in str(exc_info.value)


def test_retrieved_context_validation_relevance_score_range():
    """Testa validação de relevance_score fora do range."""
    # Teste com score abaixo do mínimo
    with pytest.raises(ValidationError) as exc_info:
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto...",
            relevance_score=-0.1
        )
    
    assert "relevance_score deve estar entre 0.0 e 1.0" in str(exc_info.value)
    
    # Teste com score acima do máximo
    with pytest.raises(ValidationError) as exc_info:
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto...",
            relevance_score=1.1
        )
    
    assert "relevance_score deve estar entre 0.0 e 1.0" in str(exc_info.value)


def test_retrieved_context_validation_chunk_type():
    """Testa validação de chunk_type inválido."""
    with pytest.raises(ValidationError) as exc_info:
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto...",
            relevance_score=0.8,
            chunk_type="invalid_type"
        )
    
    error_msg = str(exc_info.value)
    # A mensagem pode vir em ordem alfabética ("child, parent") ou não ("parent, child")
    # Aceitamos ambas as variações
    assert any(
        msg in error_msg 
        for msg in [
            "chunk_type deve ser um de: parent, child",
            "chunk_type deve ser um de: child, parent"
        ]
    )


def test_retrieved_context_default_values():
    """Testa valores padrão do RetrievedContext."""
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.8
    )
    
    assert context.metadata == {}
    assert context.chunk_type == "parent"


def test_query_response_default_search_type():
    """Testa valor padrão do search_type."""
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.8
    )
    
    response = QueryResponse(
        query="test query",
        contexts=[context],
        total_results=10,
        processing_time_ms=100.0
    )
    
    assert response.search_type == "hybrid"


def test_query_response_edge_cases():
    """Testa casos limite do QueryResponse."""
    # Score mínimo válido
    context_min = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.0
    )
    
    # Score máximo válido
    context_max = RetrievedContext(
        document_id="doc_456",
        parent_id="parent_doc_456_001",
        text="Texto...",
        relevance_score=1.0
    )
    
    response = QueryResponse(
        query="test query",
        contexts=[context_min, context_max],
        total_results=2,  # igual a len(contexts)
        processing_time_ms=0.1
    )
    
    assert response.contexts[0].relevance_score == 0.0
    assert response.contexts[1].relevance_score == 1.0
    assert response.total_results == 2


def test_query_response_with_child_chunks():
    """Testa QueryResponse com child chunks."""
    contexts = [
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto do parent...",
            relevance_score=0.92,
            chunk_type="parent"
        ),
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto do child 1...",
            relevance_score=0.88,
            chunk_type="child"
        ),
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto do child 2...",
            relevance_score=0.85,
            chunk_type="child"
        )
    ]
    
    response = QueryResponse(
        query="consulta complexa",
        contexts=contexts,
        total_results=15,
        processing_time_ms=450.3,
        search_type="hybrid"
    )
    
    assert len(response.contexts) == 3
    assert response.contexts[0].chunk_type == "parent"
    assert response.contexts[1].chunk_type == "child"
    assert response.contexts[2].chunk_type == "child"


def test_query_response_serialization():
    """Testa serialização/deserialização do QueryResponse."""
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.8
    )
    
    response = QueryResponse(
        query="test query",
        contexts=[context],
        total_results=10,
        processing_time_ms=100.0
    )
    
    # Serializa para dict
    response_dict = response.dict()
    assert response_dict["query"] == "test query"
    assert len(response_dict["contexts"]) == 1
    assert response_dict["contexts"][0]["document_id"] == "doc_123"
    
    # Serializa para JSON
    response_json = response.model_dump_json()
    assert "test query" in response_json
    assert "doc_123" in response_json
    
    # Deserializa do dict
    response_from_dict = QueryResponse(**response_dict)
    assert response_from_dict.query == "test query"
    assert response_from_dict.total_results == 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
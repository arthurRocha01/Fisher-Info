"""Testes funcionais para QueryRequest schema - GREEN Phase."""

import pytest
from pydantic import ValidationError
from fisher_info.app.models.schemas import QueryRequest


def test_query_request_creation():
    """Testa criação de QueryRequest válido."""
    request = QueryRequest(
        query="qual é a capital da frança?",
        top_k=5,
        filters={"department": "legal", "year": 2024},
        include_scores=True
    )
    
    assert request.query == "qual é a capital da frança?"
    assert request.top_k == 5
    assert request.filters == {"department": "legal", "year": 2024}
    assert request.include_scores == True


def test_query_request_default_values():
    """Testa criação com valores padrão."""
    request = QueryRequest(
        query="test query"
    )
    
    assert request.query == "test query"
    assert request.top_k == 3  # default
    assert request.filters == {}  # default
    assert request.include_scores == False  # default


def test_query_request_query_validation():
    """Testa validação da query."""
    # Query vazia deve falhar
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="")
    assert "Query não pode ser vazia" in str(exc_info.value)
    
    # Query só com espaços deve falhar
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="   ")
    assert "Query não pode ser vazia" in str(exc_info.value)
    
    # Query válida deve passar e ser trimada
    request = QueryRequest(query="  busca com espaços  ")
    assert request.query == "busca com espaços"


def test_query_request_top_k_validation():
    """Testa validação do top_k."""
    # top_k = 0 deve falhar
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="test", top_k=0)
    assert "top_k deve ser maior que 0" in str(exc_info.value)
    
    # top_k negativo deve falhar
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="test", top_k=-1)
    assert "top_k deve ser maior que 0" in str(exc_info.value)
    
    # top_k = 101 deve falhar (limite 100)
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="test", top_k=101)
    assert "top_k não pode ser maior que 100" in str(exc_info.value)
    
    # top_k = 1 deve passar (mínimo)
    request = QueryRequest(query="test", top_k=1)
    assert request.top_k == 1
    
    # top_k = 100 deve passar (máximo)
    request = QueryRequest(query="test", top_k=100)
    assert request.top_k == 100


def test_query_request_filters_optional():
    """Testa que filters é opcional com valor padrão."""
    request1 = QueryRequest(query="test")
    assert request1.filters == {}
    
    request2 = QueryRequest(query="test", filters={"key": "value"})
    assert request2.filters == {"key": "value"}


def test_query_request_include_scores_optional():
    """Testa que include_scores é opcional com valor padrão."""
    request1 = QueryRequest(query="test")
    assert request1.include_scores == False
    
    request2 = QueryRequest(query="test", include_scores=True)
    assert request2.include_scores == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
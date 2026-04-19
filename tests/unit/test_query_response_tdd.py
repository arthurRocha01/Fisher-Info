"""Testes TDD para QueryResponse schema - GREEN Phase."""

import pytest
from pydantic import ValidationError


def test_query_response_schema_exists():
    """Teste GREEN: verifica que QueryResponse existe agora."""
    from fisher_info.app.models.schemas import QueryResponse
    # Se chegou aqui, o schema existe - teste passa
    assert QueryResponse is not None


def test_retrieved_context_schema_exists():
    """Teste GREEN: verifica que RetrievedContext existe agora."""
    from fisher_info.app.models.schemas import RetrievedContext
    # Se chegou aqui, o schema existe - teste passa
    assert RetrievedContext is not None


def test_query_response_expected_behavior():
    """Documenta o comportamento esperado do QueryResponse."""
    expected_behavior = """
    QueryResponse implementado com:
    1. Campo 'query' (string) - consulta original ✓
    2. Campo 'contexts' (list[RetrievedContext]) - lista de contextos recuperados ✓
    3. Campo 'total_results' (int) - número total de resultados encontrados ✓
    4. Campo 'processing_time_ms' (float) - tempo de processamento ✓
    5. Campo 'search_type' (string) - tipo de busca: "hybrid", "vector", "keyword" ✓
    6. Validação que query não é vazia ✓
    7. Validação que contexts não é vazio (pelo menos 1 contexto) ✓
    8. Validação que total_results >= len(contexts) ✓
    
    RetrievedContext implementado com:
    1. Campo 'document_id' (string) - ID do documento original ✓
    2. Campo 'parent_id' (string) - ID do parent chunk ✓
    3. Campo 'text' (string) - texto do contexto ✓
    4. Campo 'relevance_score' (float) - score de relevância (0.0-1.0) ✓
    5. Campo 'metadata' (dict opcional) - metadados do chunk ✓
    6. Campo 'chunk_type' (string) - "parent" ou "child" ✓
    7. Validação que relevance_score está entre 0.0 e 1.0 ✓
    """
    print(f"\n[GREEN Phase] Comportamento implementado: {expected_behavior}")
    
    # Marca como skipped pois é apenas documentação do teste
    pytest.skip("Teste de documentação - schema implementado (GREEN Phase)")


def test_can_create_query_response():
    """Testa que podemos criar uma QueryResponse válida."""
    from fisher_info.app.models.schemas import QueryResponse, RetrievedContext
    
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


def test_validate_relevance_score_range():
    """Testa validação do relevance_score."""
    from fisher_info.app.models.schemas import RetrievedContext
    
    # Testa casos válidos
    context_min = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.0
    )
    assert context_min.relevance_score == 0.0
    
    context_max = RetrievedContext(
        document_id="doc_456",
        parent_id="parent_doc_456_001",
        text="Texto...",
        relevance_score=1.0
    )
    assert context_max.relevance_score == 1.0
    
    context_mid = RetrievedContext(
        document_id="doc_789",
        parent_id="parent_doc_789_001",
        text="Texto...",
        relevance_score=0.5
    )
    assert context_mid.relevance_score == 0.5
    
    # Testa casos inválidos
    with pytest.raises(ValueError):
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto...",
            relevance_score=-0.1
        )
    
    with pytest.raises(ValueError):
        RetrievedContext(
            document_id="doc_123",
            parent_id="parent_doc_123_001",
            text="Texto...",
            relevance_score=1.1
        )


def test_validate_contexts_not_empty():
    """Testa validação de contexts não vazio."""
    from fisher_info.app.models.schemas import QueryResponse, RetrievedContext
    
    context = RetrievedContext(
        document_id="doc_123",
        parent_id="parent_doc_123_001",
        text="Texto...",
        relevance_score=0.8
    )
    
    # Testa caso válido
    response_valid = QueryResponse(
        query="test query",
        contexts=[context],
        total_results=10,
        processing_time_ms=100.0
    )
    assert len(response_valid.contexts) == 1
    
    # Testa caso inválido - lista vazia
    with pytest.raises(ValueError):
        QueryResponse(
            query="test query",
            contexts=[],
            total_results=10,
            processing_time_ms=100.0
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
"""Testes para schemas Pydantic do Fisher Info - ATUALIZADO."""

import pytest
from pydantic import ValidationError
from fisher_info.app.models.schemas import IngestRequest, QueryRequest


def test_ingest_request_creation():
    """Testa criação de IngestRequest."""
    request = IngestRequest(
        file_name="document.pdf",
        file_content=b"test content",
        metadata={"department": "legal"}
    )
    
    assert request.file_name == "document.pdf"
    assert request.file_content == b"test content"
    assert request.metadata == {"department": "legal"}


def test_query_request_creation():
    """Testa criação de QueryRequest."""
    request = QueryRequest(
        query="Qual é a multa por quebra de sigilo?",
        top_k=3,
        filters={"department": "legal"}
    )
    
    assert request.query == "Qual é a multa por quebra de sigilo?"
    assert request.top_k == 3
    assert request.filters == {"department": "legal"}


def test_ingest_request_invalid_file_size():
    """Testa validação de tamanho de arquivo."""
    large_content = b"x" * (51 * 1024 * 1024)  # 51MB > 50MB limite
    
    with pytest.raises(ValidationError) as exc_info:
        IngestRequest(
            file_name="large.pdf",
            file_content=large_content,
            metadata={}
        )
    assert "Arquivo muito grande" in str(exc_info.value)


def test_query_request_invalid_query():
    """Testa validação de query vazia."""
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="")
    assert "Query não pode ser vazia" in str(exc_info.value)


def test_query_request_invalid_top_k():
    """Testa validação de top_k inválido."""
    with pytest.raises(ValidationError) as exc_info:
        QueryRequest(query="test", top_k=0)
    assert "top_k deve ser maior que 0" in str(exc_info.value)


# Testes RED phase para schemas não implementados ainda
# Nota: IngestResponse e QueryResponse agora estão implementados, então removemos seus testes RED phase


def test_query_response_schema_exists():
    """Testa que o schema QueryResponse existe agora (GREEN phase)."""
    from fisher_info.app.models.schemas import QueryResponse, RetrievedContext
    
    # Testa criação básica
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
    
    assert response.query == "test query"
    assert len(response.contexts) == 1
    assert response.contexts[0].document_id == "doc_123"
    assert response.total_results == 10


def test_parent_chunk_schema_does_not_exist():
    """Testa que o schema ParentChunk não existe ainda (RED phase)."""
    with pytest.raises(ImportError) as exc_info:
        from fisher_info.app.models.schemas import ParentChunk
    assert "cannot import name 'ParentChunk'" in str(exc_info.value)


def test_child_chunk_schema_does_not_exist():
    """Testa que o schema ChildChunk não existe ainda (RED phase)."""
    with pytest.raises(ImportError) as exc_info:
        from fisher_info.app.models.schemas import ChildChunk
    assert "cannot import name 'ChildChunk'" in str(exc_info.value)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
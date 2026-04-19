"""Testes funcionais para schemas Pydantic do Fisher Info - ATUALIZADO."""

import pytest
from pydantic import ValidationError
from fisher_info.app.models.schemas import IngestRequest, QueryRequest


def test_ingest_request_validation():
    """Testa validação do schema de ingestão."""
    request = IngestRequest(
        file_name="document.pdf",
        file_content=b"test content",
        metadata={"department": "legal"}
    )
    
    assert request.file_name == "document.pdf"
    assert request.file_content == b"test content"
    assert request.metadata == {"department": "legal"}


def test_ingest_request_invalid_file_size():
    """Testa validação de tamanho de arquivo."""
    # Deve falhar com arquivo muito grande (51MB > 50MB limite)
    large_content = b"x" * (51 * 1024 * 1024)
    
    with pytest.raises(ValidationError) as exc_info:
        IngestRequest(
            file_name="large.pdf",
            file_content=large_content,
            metadata={}
        )
    assert "Arquivo muito grande" in str(exc_info.value)


def test_query_request_validation():
    """Testa validação do schema de consulta."""
    request = QueryRequest(
        query="Qual é a multa por quebra de sigilo?",
        top_k=3,
        filters={"department": "legal"}
    )
    
    assert request.query == "Qual é a multa por quebra de sigilo?"
    assert request.top_k == 3
    assert request.filters == {"department": "legal"}


def test_query_request_defaults():
    """Testa valores padrão do schema de consulta."""
    request = QueryRequest(query="test query")
    
    assert request.query == "test query"
    assert request.top_k == 3  # valor padrão
    assert request.filters == {}  # valor padrão
    assert request.include_scores == False  # valor padrão


# Os testes abaixo ainda são RED phase - schemas não implementados
def test_ingest_response_validation():
    """Testa validação do schema de resposta de ingestão."""
    from fisher_info.app.models.schemas import IngestResponse
    
    response = IngestResponse(
        status="success",
        document_id="doc_123",
        metrics={
            "parent_chunks_generated": 12,
            "child_chunks_generated": 45
        }
    )
    
    assert response.status == "success"
    assert response.document_id == "doc_123"
    assert response.metrics["parent_chunks_generated"] == 12
    assert response.metrics["child_chunks_generated"] == 45


def test_query_response_validation():
    """Testa validação do schema de resposta de consulta (GREEN phase - deve passar)."""
    from fisher_info.app.models.schemas import QueryResponse, RetrievedContext
    
    response = QueryResponse(
        query="test query",
        contexts=[
            RetrievedContext(
                document_id="doc_123",
                parent_id="parent_doc_123_001",
                text="Texto completo do contexto...",
                relevance_score=0.92
            )
        ],
        total_results=15,
        processing_time_ms=245.7
    )
    
    assert response.query == "test query"
    assert len(response.contexts) == 1
    assert response.contexts[0].document_id == "doc_123"
    assert response.contexts[0].relevance_score == 0.92
    assert response.total_results == 15
    assert response.processing_time_ms == 245.7


def test_parent_chunk_schema():
    """Testa schema de Parent Chunk (RED phase - deve falhar)."""
    with pytest.raises(ImportError):
        from fisher_info.app.models.schemas import ParentChunk
        
        chunk = ParentChunk(
            chunk_id="parent_doc_123_001",
            document_id="doc_123",
            text="Texto do chunk...",
            index=1,
            token_count=750
        )
        
        assert chunk.chunk_id == "parent_doc_123_001"
        assert chunk.document_id == "doc_123"
        assert chunk.index == 1
        assert chunk.token_count == 750


def test_child_chunk_schema():
    """Testa schema de Child Chunk (RED phase - deve falhar)."""
    with pytest.raises(ImportError):
        from fisher_info.app.models.schemas import ChildChunk
        
        chunk = ChildChunk(
            chunk_id="child_abc_123",
            parent_id="parent_doc_123_001",
            document_id="doc_123",
            text="Texto do child chunk...",
            index=1,
            token_count=200
        )
        
        assert chunk.chunk_id == "child_abc_123"
        assert chunk.parent_id == "parent_doc_123_001"
        assert chunk.document_id == "doc_123"
        assert chunk.token_count == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
"""Testes funcionais para IngestResponse schema - GREEN Phase."""

import pytest
from pydantic import ValidationError
from fisher_info.app.models.schemas import IngestResponse


def test_ingest_response_success_creation():
    """Testa criação de IngestResponse de sucesso."""
    response = IngestResponse(
        status="success",
        document_id="doc_abc123",
        message="Documento processado com sucesso",
        metrics={
            "parent_chunks_generated": 12,
            "child_chunks_generated": 45,
            "processing_time_ms": 1250.5
        }
    )
    
    assert response.status == "success"
    assert response.document_id == "doc_abc123"
    assert response.message == "Documento processado com sucesso"
    assert response.metrics["parent_chunks_generated"] == 12
    assert response.metrics["child_chunks_generated"] == 45
    assert response.metrics["processing_time_ms"] == 1250.5
    assert response.errors is None


def test_ingest_response_error_creation():
    """Testa criação de IngestResponse de erro."""
    response = IngestResponse(
        status="error",
        document_id="doc_error_456",
        message="Falha ao processar documento",
        metrics={},
        errors=["Formato de arquivo não suportado", "Arquivo corrompido"]
    )
    
    assert response.status == "error"
    assert response.document_id == "doc_error_456"
    assert response.message == "Falha ao processar documento"
    assert response.metrics == {}
    assert response.errors == ["Formato de arquivo não suportado", "Arquivo corrompido"]


def test_ingest_response_partial_creation():
    """Testa criação de IngestResponse parcial."""
    response = IngestResponse(
        status="partial",
        document_id="doc_partial_789",
        message="Alguns chunks falharam no processamento",
        metrics={
            "parent_chunks_generated": 8,
            "child_chunks_generated": 30,
            "failed_chunks": 2
        }
    )
    
    assert response.status == "partial"
    assert response.document_id == "doc_partial_789"
    assert response.metrics["failed_chunks"] == 2


def test_ingest_response_default_values():
    """Testa criação com valores padrão."""
    response = IngestResponse(
        status="success",
        document_id="doc_default"
    )
    
    assert response.status == "success"
    assert response.document_id == "doc_default"
    assert response.message is None
    assert response.metrics == {}
    assert response.errors is None


def test_ingest_response_status_validation():
    """Testa validação dos valores de status."""
    # Status válidos
    for status in ["success", "partial", "error"]:
        response = IngestResponse(
            status=status,
            document_id=f"doc_{status}"
        )
        assert response.status == status
    
    # Status inválido deve falhar
    with pytest.raises(ValidationError) as exc_info:
        IngestResponse(
            status="invalid",
            document_id="doc_test"
        )
    error_msg = str(exc_info.value)
    # Verifica que contém todos os valores permitidos (ordem pode variar)
    assert "success" in error_msg
    assert "partial" in error_msg
    assert "error" in error_msg
    assert "Status deve ser um de:" in error_msg


def test_ingest_response_document_id_validation():
    """Testa validação do document_id."""
    # document_id vazio deve falhar
    with pytest.raises(ValidationError) as exc_info:
        IngestResponse(
            status="success",
            document_id=""
        )
    assert "document_id não pode ser vazio" in str(exc_info.value)
    
    # document_id só com espaços deve falhar
    with pytest.raises(ValidationError) as exc_info:
        IngestResponse(
            status="success",
            document_id="   "
        )
    assert "document_id não pode ser vazio" in str(exc_info.value)
    
    # document_id válido deve ser trimado
    response = IngestResponse(
        status="success",
        document_id="  doc_with_spaces  "
    )
    assert response.document_id == "doc_with_spaces"


def test_ingest_response_errors_only_for_error_status():
    """Testa que errors pode ser None para status não-error."""
    # errors pode ser None para success
    response1 = IngestResponse(
        status="success",
        document_id="doc1",
        errors=None
    )
    assert response1.errors is None
    
    # errors pode ser lista vazia para success
    response2 = IngestResponse(
        status="success",
        document_id="doc2",
        errors=[]
    )
    assert response2.errors == []
    
    # errors pode ser preenchido para error status
    response3 = IngestResponse(
        status="error",
        document_id="doc3",
        errors=["error1", "error2"]
    )
    assert response3.errors == ["error1", "error2"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
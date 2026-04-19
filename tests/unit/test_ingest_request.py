"""Testes reais para schemas Pydantic (GREEN phase)."""

import pytest
from pydantic import ValidationError


def test_ingest_request_creation():
    """Testa criação de IngestRequest válido (GREEN phase)."""
    from fisher_info.app.models.schemas import IngestRequest
    
    # Criação bem-sucedida
    request = IngestRequest(
        file_name="test.pdf",
        file_content=b"conteudo de teste",
        metadata={"source": "test", "department": "legal"}
    )
    
    assert request.file_name == "test.pdf"
    assert request.file_content == b"conteudo de teste"
    assert request.metadata == {"source": "test", "department": "legal"}


def test_ingest_request_default_metadata():
    """Testa criação com metadata padrão."""
    from fisher_info.app.models.schemas import IngestRequest
    
    request = IngestRequest(
        file_name="document.txt",
        file_content=b"texto"
    )
    
    assert request.file_name == "document.txt"
    assert request.file_content == b"texto"
    assert request.metadata == {}  # default_factory=dict


def test_ingest_request_file_name_validation():
    """Testa validação do nome do arquivo."""
    from fisher_info.app.models.schemas import IngestRequest
    
    # Nome vazio deve falhar
    with pytest.raises(ValidationError) as exc_info:
        IngestRequest(
            file_name="   ",
            file_content=b"test"
        )
    assert "Nome do arquivo não pode ser vazio" in str(exc_info.value)
    
    # Extensão não permitida deve falhar
    with pytest.raises(ValidationError) as exc_info:
        IngestRequest(
            file_name="image.jpg",
            file_content=b"test"
        )
    assert "Extensão não permitida" in str(exc_info.value)
    
    # Extensões permitidas devem funcionar
    for ext in ['.pdf', '.txt', '.docx', '.md', '.html']:
        request = IngestRequest(
            file_name=f"document{ext}",
            file_content=b"test"
        )
        assert request.file_name == f"document{ext}"


def test_ingest_request_file_size_validation():
    """Testa validação do tamanho do arquivo."""
    from fisher_info.app.models.schemas import IngestRequest
    
    # Arquivo de 51MB deve falhar (limite é 50MB)
    large_content = b"x" * (51 * 1024 * 1024)  # 51MB
    
    with pytest.raises(ValidationError) as exc_info:
        IngestRequest(
            file_name="large.pdf",
            file_content=large_content
        )
    assert "Arquivo muito grande" in str(exc_info.value)
    
    # Arquivo de 49MB deve passar
    ok_content = b"x" * (49 * 1024 * 1024)  # 49MB
    
    request = IngestRequest(
        file_name="ok.pdf",
        file_content=ok_content
    )
    assert len(request.file_content) == 49 * 1024 * 1024


def test_ingest_request_case_insensitive_extension():
    """Testa que extensões em maiúsculas também funcionam."""
    from fisher_info.app.models.schemas import IngestRequest
    
    for ext in ['.PDF', '.TXT', '.DOCX', '.MD', '.HTML']:
        request = IngestRequest(
            file_name=f"document{ext}",
            file_content=b"test"
        )
        assert request.file_name == f"document{ext}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
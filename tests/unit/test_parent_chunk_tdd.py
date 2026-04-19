"""Testes TDD para o schema ParentChunk."""

import pytest
from typing import Dict, Any


def test_parent_chunk_schema_does_not_exist():
    """RED Phase: Testa que o schema ParentChunk não existe ainda."""
    # Schema já implementado - RED phase completada
    pytest.skip("ParentChunk schema já implementado - RED phase completada")


def test_parent_chunk_should_have_required_fields():
    """Testa os campos obrigatórios do ParentChunk."""
    from fisher_info.app.models.schemas import ParentChunk
    
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_doc_123_001",
        text="Texto do parent chunk com aproximadamente 750 tokens...",
        token_count=750,
        metadata={"source": "document.pdf", "page": 1},
        child_chunk_ids=["child_001", "child_002", "child_003"]
    )
    
    assert chunk.document_id == "doc_123"
    assert chunk.chunk_id == "parent_doc_123_001"
    assert chunk.token_count == 750
    assert chunk.metadata == {"source": "document.pdf", "page": 1}
    assert chunk.child_chunk_ids == ["child_001", "child_002", "child_003"]


def test_parent_chunk_token_count_validation():
    """Testa validação de token_count (700-800 tokens)."""
    from fisher_info.app.models.schemas import ParentChunk
    
    # Validação de token_count mínimo
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="texto curto",
            token_count=600,  # Abaixo do mínimo
            metadata={},
            child_chunk_ids=[]
        )
    assert "token_count deve ser pelo menos 700 tokens" in str(exc_info.value)
    
    # Validação de token_count máximo
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="texto muito longo",
            token_count=900,  # Acima do máximo
            metadata={},
            child_chunk_ids=[]
        )
    assert "token_count não pode exceder 800 tokens" in str(exc_info.value)


def test_parent_chunk_text_not_empty():
    """Testa que texto não pode ser vazio."""
    from fisher_info.app.models.schemas import ParentChunk
    
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="",  # Texto vazio
            token_count=750,
            metadata={},
            child_chunk_ids=[]
        )
    assert "text não pode ser vazio" in str(exc_info.value)


def test_parent_chunk_metadata_default():
    """Testa que metadata tem valor padrão."""
    from fisher_info.app.models.schemas import ParentChunk
    
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto do chunk",
        token_count=750,
        # metadata não fornecido, deve usar default
        child_chunk_ids=[]
    )
    assert chunk.metadata == {}


def test_parent_chunk_child_chunk_ids_default():
    """Testa que child_chunk_ids tem valor padrão."""
    from fisher_info.app.models.schemas import ParentChunk
    
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto do chunk",
        token_count=750,
        metadata={}
        # child_chunk_ids não fornecido, deve usar default
    )
    assert chunk.child_chunk_ids == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
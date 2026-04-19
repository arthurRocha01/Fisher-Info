"""Testes TDD para o schema ChildChunk."""

import pytest
from typing import Dict, Any


def test_child_chunk_schema_does_not_exist():
    """RED Phase: Testa que o schema ChildChunk não existe ainda."""
    # Schema já implementado - RED phase completada
    pytest.skip("ChildChunk schema já implementado - RED phase completada")


def test_child_chunk_should_have_required_fields():
    """Testa os campos obrigatórios do ChildChunk."""
    from fisher_info.app.models.schemas import ChildChunk
    
    chunk = ChildChunk(
        parent_id="parent_doc_123_001",
        chunk_id="child_parent_001_001",
        text="Texto do child chunk com aproximadamente 200 tokens...",
        token_count=200,
        metadata={"source": "document.pdf", "section": "introduction"},
        document_id="doc_123"
    )
    
    assert chunk.parent_id == "parent_doc_123_001"
    assert chunk.chunk_id == "child_parent_001_001"
    assert chunk.token_count == 200
    assert chunk.metadata == {"source": "document.pdf", "section": "introduction"}
    assert chunk.document_id == "doc_123"


def test_child_chunk_token_count_validation():
    """Testa validação de token_count (150-250 tokens)."""
    from fisher_info.app.models.schemas import ChildChunk
    
    # Validação de token_count mínimo
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="texto muito curto",
            token_count=100,  # Abaixo do mínimo
            metadata={},
            document_id="doc_123"
        )
    assert "token_count deve ser pelo menos 150 tokens" in str(exc_info.value)
    
    # Validação de token_count máximo
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="texto muito longo",
            token_count=300,  # Acima do máximo
            metadata={},
            document_id="doc_123"
        )
    assert "token_count não pode exceder 250 tokens" in str(exc_info.value)


def test_child_chunk_text_not_empty():
    """Testa que texto não pode ser vazio."""
    from fisher_info.app.models.schemas import ChildChunk
    
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="",  # Texto vazio
            token_count=200,
            metadata={},
            document_id="doc_123"
        )
    assert "text não pode ser vazio" in str(exc_info.value)


def test_child_chunk_parent_id_not_empty():
    """Testa que parent_id não pode ser vazio."""
    from fisher_info.app.models.schemas import ChildChunk
    
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="",  # parent_id vazio
            chunk_id="child_001",
            text="Texto válido",
            token_count=200,
            metadata={},
            document_id="doc_123"
        )
    assert "parent_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_document_id_not_empty():
    """Testa que document_id não pode ser vazio."""
    from fisher_info.app.models.schemas import ChildChunk
    
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="Texto válido",
            token_count=200,
            metadata={},
            document_id=""  # document_id vazio
        )
    assert "document_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_metadata_default():
    """Testa que metadata tem valor padrão."""
    from fisher_info.app.models.schemas import ChildChunk
    
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Texto do chunk",
        token_count=200,
        document_id="doc_123"
        # metadata não fornecido, deve usar default
    )
    assert chunk.metadata == {}


def test_child_chunk_relationship_with_parent():
    """Testa relação ChildChunk -> ParentChunk."""
    from fisher_info.app.models.schemas import ChildChunk, ParentChunk
    
    parent = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto do parent",
        token_count=750,
        child_chunk_ids=["child_001"]
    )
    
    child = ChildChunk(
        parent_id=parent.chunk_id,
        chunk_id="child_001",
        text="Texto do child",
        token_count=200,
        document_id=parent.document_id
    )
    
    assert child.parent_id == parent.chunk_id
    assert child.document_id == parent.document_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
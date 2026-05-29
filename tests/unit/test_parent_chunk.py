"""Testes funcionais para o schema ParentChunk."""

import pytest
from fisher_info.app.models.schemas import ParentChunk


def test_create_parent_chunk_with_valid_data():
    """Testa criação de ParentChunk com dados válidos."""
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
    assert chunk.embedding_vector is None


def test_parent_chunk_with_default_values():
    """Testa criação de ParentChunk com valores padrão."""
    chunk = ParentChunk(
        document_id="doc_456",
        chunk_id="parent_doc_456_001",
        text="Outro texto de exemplo",
        token_count=720
    )
    
    assert chunk.document_id == "doc_456"
    assert chunk.chunk_id == "parent_doc_456_001"
    assert chunk.token_count == 720
    assert chunk.metadata == {}  # default
    assert chunk.child_chunk_ids == []  # default
    assert chunk.embedding_vector is None  # default


def test_parent_chunk_token_count_minimum():
    """Testa token_count mínimo (700 tokens)."""
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto com exatamente 700 tokens",
        token_count=700
    )
    assert chunk.token_count == 700


def test_parent_chunk_token_count_maximum():
    """Testa token_count máximo (800 tokens)."""
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto com exatamente 800 tokens",
        token_count=800
    )
    assert chunk.token_count == 800


def test_parent_chunk_token_count_below_minimum():
    """Testa validação de token_count abaixo do mínimo."""
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="Texto muito curto",
            token_count=699  # Abaixo do mínimo
        )
    assert "token_count deve ser pelo menos 700 tokens" in str(exc_info.value)


def test_parent_chunk_token_count_above_maximum():
    """Testa validação de token_count acima do máximo."""
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="Texto muito longo",
            token_count=801  # Acima do máximo
        )
    assert "token_count não pode exceder 800 tokens" in str(exc_info.value)


def test_parent_chunk_empty_text():
    """Testa validação de texto vazio."""
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="",  # Texto vazio
            token_count=750
        )
    assert "text não pode ser vazio" in str(exc_info.value)


def test_parent_chunk_whitespace_text():
    """Testa que texto com apenas espaços em branco é rejeitado."""
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="parent_001",
            text="   \t\n  ",  # Apenas whitespace
            token_count=750
        )
    assert "text não pode ser vazio" in str(exc_info.value)


def test_parent_chunk_empty_document_id():
    """Testa validação de document_id vazio."""
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="",  # document_id vazio
            chunk_id="parent_001",
            text="Texto válido",
            token_count=750
        )
    assert "document_id não pode ser vazio" in str(exc_info.value)


def test_parent_chunk_empty_chunk_id():
    """Testa validação de chunk_id vazio."""
    with pytest.raises(ValueError) as exc_info:
        ParentChunk(
            document_id="doc_123",
            chunk_id="",  # chunk_id vazio
            text="Texto válido",
            token_count=750
        )
    assert "chunk_id não pode ser vazio" in str(exc_info.value)


def test_parent_chunk_with_embedding_vector():
    """Testa ParentChunk com vetor de embeddings."""
    embedding = [0.1, 0.2, 0.3, 0.4, 0.5] * 64  # 320 dimensões (exemplo)
    
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto com embeddings",
        token_count=750,
        embedding_vector=embedding
    )
    
    assert chunk.embedding_vector == embedding
    assert len(chunk.embedding_vector) == 320


def test_parent_chunk_text_trimming():
    """Testa que espaços em branco no início/fim do texto são removidos."""
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="  Texto com espaços no início e fim   \n",
        token_count=750
    )
    assert chunk.text == "Texto com espaços no início e fim"


def test_parent_chunk_metadata_update():
    """Testa que metadata pode ser atualizado após criação."""
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto de exemplo",
        token_count=750,
        metadata={"initial": "value"}
    )
    
    # Atualizar metadata
    chunk.metadata["new_key"] = "new_value"
    assert chunk.metadata == {"initial": "value", "new_key": "new_value"}


def test_parent_chunk_child_chunk_ids_update():
    """Testa que child_chunk_ids pode ser atualizado após criação."""
    chunk = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto de exemplo",
        token_count=750,
        child_chunk_ids=["child_001"]
    )
    
    # Adicionar mais child chunks
    chunk.child_chunk_ids.append("child_002")
    assert chunk.child_chunk_ids == ["child_001", "child_002"]


def test_parent_chunk_example_from_schema():
    """Testa o exemplo definido no schema."""
    example = ParentChunk.model_config["json_schema_extra"]["example"]
    chunk = ParentChunk(**example)
    
    assert chunk.document_id == "doc_123"
    assert chunk.chunk_id == "parent_doc_123_001"
    assert chunk.token_count == 750
    assert chunk.metadata["source"] == "wikipedia_pt"
    assert chunk.child_chunk_ids == ["child_001", "child_002", "child_003"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
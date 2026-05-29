"""Testes funcionais para o schema ChildChunk."""

import pytest
from fisher_info.app.models.schemas import ChildChunk, ParentChunk


def test_create_child_chunk_with_valid_data():
    """Testa criação de ChildChunk com dados válidos."""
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
    assert chunk.embedding_vector is None


def test_child_chunk_with_default_values():
    """Testa criação de ChildChunk com valores padrão."""
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Outro texto de exemplo",
        token_count=180,
        document_id="doc_456"
    )
    
    assert chunk.parent_id == "parent_001"
    assert chunk.chunk_id == "child_001"
    assert chunk.token_count == 180
    assert chunk.metadata == {}  # default
    assert chunk.embedding_vector is None  # default
    assert chunk.document_id == "doc_456"


def test_child_chunk_token_count_minimum():
    """Testa token_count mínimo (150 tokens)."""
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Texto com exatamente 150 tokens",
        token_count=150,
        document_id="doc_123"
    )
    assert chunk.token_count == 150


def test_child_chunk_token_count_maximum():
    """Testa token_count máximo (250 tokens)."""
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Texto com exatamente 250 tokens",
        token_count=250,
        document_id="doc_123"
    )
    assert chunk.token_count == 250


def test_child_chunk_token_count_below_minimum():
    """Testa validação de token_count abaixo do mínimo."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="Texto muito curto",
            token_count=149,  # Abaixo do mínimo
            document_id="doc_123"
        )
    assert "token_count deve ser pelo menos 150 tokens" in str(exc_info.value)


def test_child_chunk_token_count_above_maximum():
    """Testa validação de token_count acima do máximo."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="Texto muito longo",
            token_count=251,  # Acima do máximo
            document_id="doc_123"
        )
    assert "token_count não pode exceder 250 tokens" in str(exc_info.value)


def test_child_chunk_empty_text():
    """Testa validação de texto vazio."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="",  # Texto vazio
            token_count=200,
            document_id="doc_123"
        )
    assert "text não pode ser vazio" in str(exc_info.value)


def test_child_chunk_empty_parent_id():
    """Testa validação de parent_id vazio."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="",  # parent_id vazio
            chunk_id="child_001",
            text="Texto válido",
            token_count=200,
            document_id="doc_123"
        )
    assert "parent_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_empty_chunk_id():
    """Testa validação de chunk_id vazio."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="",  # chunk_id vazio
            text="Texto válido",
            token_count=200,
            document_id="doc_123"
        )
    assert "chunk_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_empty_document_id():
    """Testa validação de document_id vazio."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="Texto válido",
            token_count=200,
            document_id=""  # document_id vazio
        )
    assert "document_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_with_embedding_vector():
    """Testa ChildChunk com vetor de embeddings."""
    embedding = [0.1, 0.2, 0.3, 0.4, 0.5] * 64  # 320 dimensões (exemplo)
    
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Texto com embeddings",
        token_count=200,
        document_id="doc_123",
        embedding_vector=embedding
    )
    
    assert chunk.embedding_vector == embedding
    assert len(chunk.embedding_vector) == 320


def test_child_chunk_text_trimming():
    """Testa que espaços em branco no início/fim do texto são removidos."""
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="  Texto com espaços no início e fim   \n",
        token_count=200,
        document_id="doc_123"
    )
    assert chunk.text == "Texto com espaços no início e fim"


def test_child_chunk_metadata_update():
    """Testa que metadata pode ser atualizado após criação."""
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Texto de exemplo",
        token_count=200,
        document_id="doc_123",
        metadata={"initial": "value"}
    )
    
    # Atualizar metadata
    chunk.metadata["new_key"] = "new_value"
    assert chunk.metadata == {"initial": "value", "new_key": "new_value"}


def test_child_chunk_relationship_with_parent():
    """Testa relação ChildChunk -> ParentChunk."""
    # Criar parent chunk
    parent = ParentChunk(
        document_id="doc_123",
        chunk_id="parent_001",
        text="Texto do parent chunk com aproximadamente 750 tokens...",
        token_count=750,
        child_chunk_ids=["child_001"]
    )
    
    # Criar child chunk associado
    child = ChildChunk(
        parent_id=parent.chunk_id,
        chunk_id="child_001",
        text="Texto do child chunk",
        token_count=200,
        document_id=parent.document_id
    )
    
    assert child.parent_id == parent.chunk_id
    assert child.document_id == parent.document_id
    assert child.chunk_id in parent.child_chunk_ids


def test_child_chunk_example_from_schema():
    """Testa o exemplo definido no schema."""
    example = ChildChunk.model_config["json_schema_extra"]["example"]
    chunk = ChildChunk(**example)
    
    assert chunk.parent_id == "parent_doc_123_001"
    assert chunk.chunk_id == "child_parent_001_001"
    assert chunk.token_count == 200
    assert chunk.metadata["source"] == "wikipedia_pt"
    assert chunk.document_id == "doc_123"


def test_child_chunk_whitespace_parent_id():
    """Testa que parent_id com apenas espaços em branco é rejeitado."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="   \t\n  ",  # Apenas whitespace
            chunk_id="child_001",
            text="Texto válido",
            token_count=200,
            document_id="doc_123"
        )
    assert "parent_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_whitespace_document_id():
    """Testa que document_id com apenas espaços em branco é rejeitado."""
    with pytest.raises(ValueError) as exc_info:
        ChildChunk(
            parent_id="parent_001",
            chunk_id="child_001",
            text="Texto válido",
            token_count=200,
            document_id="   \t\n  "  # Apenas whitespace
        )
    assert "document_id não pode ser vazio" in str(exc_info.value)


def test_child_chunk_mid_range_token_count():
    """Testa token_count no meio do range permitido."""
    chunk = ChildChunk(
        parent_id="parent_001",
        chunk_id="child_001",
        text="Texto com token_count no meio do range",
        token_count=200,  # No meio do range 150-250
        document_id="doc_123"
    )
    assert 150 <= chunk.token_count <= 250


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
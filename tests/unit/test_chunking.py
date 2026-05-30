import pytest
import tiktoken
from fisher_info.app.utils.chunking import ParentChildChunker

@pytest.fixture
def chunker():
    """Fixture que fornece um chunker com tokenizer padrão."""
    tokenizer = tiktoken.get_encoding("cl100k_base")
    return ParentChildChunker(tokenizer)

@pytest.fixture
def short_text():
    """Text curto (< 250 tokens) para testar caso mínimo."""
    return "hello world " * 100

@pytest.fixture
def long_text():
    """Texto longo para testar multíplos parents com overleap."""
    return "The city of Paris is know for its iconic monuments such as the Eiffel tower." * 100

class TestParentChildChunker:
    def test_chunk_short_text_returns_one_parent(self, chunker, short_text):
        """Texto abaixo de 700 tokens deve gerar 1 parent chunk."""
        parents, children = chunker.chunk(short_text, "doc_001")

        assert children[0].parent_id == "parent_doc_001_0000"

    def test_chunk_short_text_returns_one_chunk(self, chunker, short_text):
        """Texto abaixo de 700 tokens deve gerar 1 child chunk. """
        parents, children = chunker.chunk(short_text, "doc_001")
        
        assert len(children) == 1


    def test_chunk_short_text_refers_to_parent(self, chunker, short_text):
        parents, children = chunker.chunk(short_text, "doc_001")

        assert children[0].parent_id == parents[0].chunk_id

    def test_chunk_generate_uniques_ids(self, chunker, long_text):
        parents, children = chunker.chunk(long_text, "doc_001")

        for parent in parents:
            assert parent.chunk_id.startswith("parent_doc_001_")

            suffix = parent.chunk_id.split("_")[-1]
            assert suffix.isdigit()

    def test_chunk_preserves_document_id(self, chunker, long_text):
        parents, children = chunker.chunk(long_text, "doc_xyz")

        for parent in parents:
            assert parent.document_id == "doc_xyz"
        
        for child in children:
            assert child.document_id == "doc_xyz"

    def test_chunk_respects_parent_max_token_limit(self, chunker, long_text):
        parents, children = chunker.chunk(long_text, "doc_001")

        for parent in parents:
            assert parent.token_count <= 800

    def test_chunk_respects_child_max_token_limit(self, chunker, long_text):
        parents, children = chunker.chunk(long_text, "doc_001")

        for child in children:
            assert child.token_count <= 250

    def test_chunk_parents_have_overlapping_content(self, chunker):
        text = "Paris is a beautiful and interesting city full of history and culture." * 300
        parents, children = chunker.chunk(text, "doc_001")

        if len(parents) > 1:
            parent1_end = parents[0].text[-200:]
            parent2_start = parents[1].text[200:]

            assert len(set(parent1_end.split()) & set(parent2_start.split())) > 0

    def test_chunk_long_text_create_multiples_parents(self, chunker, long_text):
        parents, children = chunker.chunk(long_text, "doc_001")

        assert len(parents) > 1


    def test_chunk_with_multiples_children_per_parent(self, chunker):
        text = "Paris is a beautiful and interesting city full history and culture." * 300
        parents, children = chunker.chunk(text, "doc_001")

        parent_ids = {p.chunk_id: 0 for p in parents}
        for child in children:
            parent_ids[child.parent_id] += 1

        assert any(count > 1 for count in parent_ids.values())

    def test_chunk_empty_text_raises_error(self, chunker):
        with pytest.raises(ValueError, match="The text cannot be empty"):
            chunker.chunk("", "doc_001")
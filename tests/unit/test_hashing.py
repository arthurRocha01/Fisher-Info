"""Testes para o módulo de hashing e normalização."""

import pytest
from fisher_info.app.utils.hashing import hash_document, normalize_text

class TestHashDocument:
    def test_hash_documment_returns_consistent_hash(self):
        """Mesmo conteúdo deve gerar o mesmo hash."""
        content = b"document content"
        hash1 = hash_document(content)
        hash2 = hash_document(content)

        assert hash1 == hash2

    def test_hash_document_differs_for_different_content(self):
        """Conteúdos diferentes devem gerar hashers diferentes."""
        hash1 = hash_document(b"content A")
        hash2 = hash_document(b"content B")

        assert hash1 != hash2

    def test_hash_document_returns_hex_string(self):
        """Hash deve ser uma string hexadecimal."""
        result = hash_document(b"test")

        assert isinstance(result, str)
        assert len(result) == 64
        assert all(c in '0123456789abcdef' for c in result)

class TestNormalizeText:
    """Testes para normalize_text()"""

    def test_normalize_text_remove_extra_spaces(self):
        """Espaços múltiplos devem ser colapsados em um."""
        result = normalize_text("text with  spaces")

        assert result == "text with spaces"

    def test_normalize_text_strips_whitespace(self):
        """Espaçõs no início e fim devem ser removidos."""
        result = normalize_text(" text with spaces ")

        assert result == "text with spaces"

    def test_normalize_text_removes_tabs_and_newlines(self):
        """Tabs e quebra de linhas devem virar espaço simples."""
        result = normalize_text("line1\nline2\ttable")

        assert result == "line1 line2 table"

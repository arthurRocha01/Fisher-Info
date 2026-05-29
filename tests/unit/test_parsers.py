import pytest
from fisher_info.app.utils.parsers import ParsedDocument, DocumentParser

class TestParsedDocument:
    def test_parsed_document_has_required_fields(self):
        """ParsedDocument deve ter o campos obrigatórios."""
        doc = ParsedDocument(
            file_name="test.txt",
            content="content",
            metadata={"key": "value"},
            source_format="txt"
        )

        assert doc.file_name == "test.txt"
        assert doc.content == "content"
        assert doc.metadata == {"key": "value"}
        assert doc.source_format == "txt"


class TestDocumentParser:
    def test_parse_txt_returns_content(self):
        parser = DocumentParser()
        content = b"txt file content"
        result = parser.parse("document.txt", content)

        assert result.content == "txt file content"
        assert result.source_format == "txt"
        assert result.file_name == "document.txt"

    def test_parse_md_returns_content(self):
        parser = DocumentParser()
        content = b"md file content"
        result = parser.parse("document.md", content)

        assert result.content == "md file content"
        assert result.source_format == "md"
        assert result.file_name == "document.md"

    def test_parse_docx_returns_content(self, mocker):
        parser = DocumentParser()
        content = b"fake docx content"

        mock_docx = mocker.patch("fisher_info.app.utils.parsers.Document")
        mock_docx.return_value.paragraphs = [
            mocker.Mock(text="Paragraph 1"),
            mocker.Mock(text="Paragraph 2"),
        ]

        result = parser.parse("document.docx", content)

        assert "Paragraph 1" in result.content
        assert "Paragraph 2" in result.content
        assert result.source_format == "docx"

    def test_parse_unsupported_format_raises_error(self):
        parser = DocumentParser()

        with pytest.raises(ValueError, match="Formato '.xyz' não suportado. Formatos aceitos: .txt, .md, .docx"):
            parser.parse("file.xyz", b"content")
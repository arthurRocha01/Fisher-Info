from dataclasses import dataclass, field
from io import BytesIO

import pdfplumber
from docx import Document

@dataclass
class ParsedDocument:
    file_name: str
    content: str
    metadata: dict = field(default_factory=dict)
    source_format: str = ""

class DocumentParser:
    SUPPORTED_FORMATS = {
        ".txt": "txt",
        ".md": "md",
        ".docx": "docx"
    }

    def _get_format(self, file_name: str) -> str:
        ext = self._get_extension(file_name)
        fmt = self.SUPPORTED_FORMATS.get(ext)

        if fmt is None:
            allowed = ", ".join(self.SUPPORTED_FORMATS.keys())
            raise (
                ValueError(f"Formato '{ext}' não suportado. Formatos aceitos: {allowed}")
            )
        
        return fmt
    
    def _get_extension(self, file_name: str) -> str:
        idx = file_name.rfind(".")

        if idx == -1:
            return ""
        
        return file_name[idx:].lower()
    
    def parse(self, file_name: str, content: bytes) -> ParsedDocument:
        fmt = self._get_format(file_name)

        if (fmt == "txt"):
            text = self._parse_txt(content)
        elif (fmt == "md"): 
            text = self._parse_txt(content)
        elif (fmt == "pdf"):
            text = self._parse_pdf(content)
        elif (fmt == "docx"):
            text = self._parse_docx(content)
        else:
            raise ValueError(f"Formato '{fmt}' não suportado internamente.")
        
        return ParsedDocument(
            file_name=file_name,
            content=text,
            source_format=fmt,
            metadata={"interferred_enconding": "utf-8"},
        )
    
    def _parse_txt(self, content: bytes) -> str:
        return content.decode("utf-8")
    
    def _parse_pdf(self, content: bytes) -> str:
        pages_text = []
        
        with pdfplumber.open(BytesIO(content)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()

                if text:
                    pages_text.append(text)

        return "\n\n".join(pages_text)
    
    def _parse_docx(self, content: bytes) -> str:
        doc = Document(BytesIO(content))
        paragraphs = []

        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)

        return "\n\n".join(paragraphs)
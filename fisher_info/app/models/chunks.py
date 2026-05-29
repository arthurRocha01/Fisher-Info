"""Schemas Pydantic para chunks (Parent e Child) do sistema RAG."""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict


class ParentChunk(BaseModel):
    """Schema para um parent chunk (700-800 tokens)."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "document_id": "doc_123",
                "chunk_id": "parent_doc_123_001",
                "text": "Paris é a capital e a mais populosa cidade da França, com uma população estimada em 2,2 milhões de habitantes em 2023. Situada no norte do país, na região da Île-de-France, às margens do rio Sena, a cidade é um importante centro cultural, político e econômico da Europa. Paris é conhecida mundialmente por seus monumentos icônicos como a Torre Eiffel, o Arco do Triunfo, a Catedral de Notre-Dame e o Museu do Louvre, que abriga a famosa Mona Lisa. A cidade também é famosa por sua gastronomia, moda e vida noturna vibrante. Paris é dividida em 20 arrondissements (distritos) e é servida por um extenso sistema de metrô. A cidade tem um clima oceânico com verões amenos e invernos frios. Paris é sede de várias organizações internacionais, incluindo a UNESCO, a OCDE e a Câmara de Comércio Internacional.",
                "token_count": 750,
                "metadata": {
                    "source": "wikipedia_pt",
                    "language": "portuguese",
                    "topic": "geography"
                },
                "child_chunk_ids": ["child_001", "child_002", "child_003"],
                "embedding_vector": None
            }
        }
    )

    document_id: str = Field(..., description="ID do documento original")
    chunk_id: str = Field(..., description="ID único do parent chunk")
    text: str = Field(..., description="Texto do parent chunk (700-800 tokens)")
    token_count: int = Field(..., description="Contagem de tokens no texto")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados do chunk")
    child_chunk_ids: list[str] = Field(default_factory=list, description="IDs dos child chunks associados")
    embedding_vector: Optional[list[float]] = Field(default=None, description="Vetor de embeddings (opcional)")

    @field_validator('document_id')
    @classmethod
    def validate_document_id_not_empty(cls, v):
        """Valida que document_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("document_id não pode ser vazio")
        return v.strip()

    @field_validator('chunk_id')
    @classmethod
    def validate_chunk_id_not_empty(cls, v):
        """Valida que chunk_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("chunk_id não pode ser vazio")
        return v.strip()

    @field_validator('text')
    @classmethod
    def validate_text_not_empty(cls, v):
        """Valida que texto não é vazio."""
        if not v or not v.strip():
            raise ValueError("text não pode ser vazio")
        return v.strip()

    @field_validator('token_count')
    @classmethod
    def validate_token_count_range(cls, v):
        """Valida que token_count está entre 700 e 800 tokens."""
        if v < 700:
            raise ValueError("token_count deve ser pelo menos 700 tokens")
        if v > 800:
            raise ValueError("token_count não pode exceder 800 tokens")
        return v


class ChildChunk(BaseModel):
    """Schema para um child chunk (150-250 tokens)."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "parent_id": "parent_doc_123_001",
                "chunk_id": "child_parent_001_001",
                "text": "Paris é a capital da França, conhecida mundialmente por seus monumentos icônicos como a Torre Eiffel, o Arco do Triunfo e a Catedral de Notre-Dame. A cidade é um importante centro cultural, político e econômico da Europa, situada às margens do rio Sena.",
                "token_count": 200,
                "metadata": {
                    "source": "wikipedia_pt",
                    "language": "portuguese",
                    "section": "overview"
                },
                "embedding_vector": None,
                "document_id": "doc_123"
            }
        }
    )

    parent_id: str = Field(..., description="ID do parent chunk associado")
    chunk_id: str = Field(..., description="ID único do child chunk")
    text: str = Field(..., description="Texto do child chunk (150-250 tokens)")
    token_count: int = Field(..., description="Contagem de tokens no texto")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados do chunk")
    embedding_vector: Optional[list[float]] = Field(default=None, description="Vetor de embeddings (opcional)")
    document_id: str = Field(..., description="ID do documento original (herdado do parent)")

    @field_validator('parent_id')
    @classmethod
    def validate_parent_id_not_empty(cls, v):
        """Valida que parent_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("parent_id não pode ser vazio")
        return v.strip()

    @field_validator('chunk_id')
    @classmethod
    def validate_chunk_id_not_empty(cls, v):
        """Valida que chunk_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("chunk_id não pode ser vazio")
        return v.strip()

    @field_validator('text')
    @classmethod
    def validate_text_not_empty(cls, v):
        """Valida que texto não é vazio."""
        if not v or not v.strip():
            raise ValueError("text não pode ser vazio")
        return v.strip()

    @field_validator('token_count')
    @classmethod
    def validate_token_count_range(cls, v):
        """Valida que token_count está entre 150 e 250 tokens."""
        if v < 150:
            raise ValueError("token_count deve ser pelo menos 150 tokens")
        if v > 250:
            raise ValueError("token_count não pode exceder 250 tokens")
        return v

    @field_validator('document_id')
    @classmethod
    def validate_document_id_not_empty(cls, v):
        """Valida que document_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("document_id não pode ser vazio")
        return v.strip()

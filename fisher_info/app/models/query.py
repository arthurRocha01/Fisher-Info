"""Schemas Pydantic para consulta ao sistema RAG."""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict, ValidationInfo


class RetrievedContext(BaseModel):
    """Schema para contexto recuperado em uma resposta de consulta."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "document_id": "doc_123",
                "parent_id": "parent_doc_123_001",
                "text": "Paris é a capital da França...",
                "relevance_score": 0.95,
                "metadata": {"source": "wikipedia", "language": "pt"},
                "chunk_type": "parent"
            }
        }
    )

    document_id: str = Field(..., description="ID do documento original")
    parent_id: str = Field(..., description="ID do parent chunk")
    text: str = Field(..., description="Texto do contexto")
    relevance_score: float = Field(..., description="Score de relevância (0.0-1.0)")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadados do chunk")
    chunk_type: str = Field(default="parent", description="Tipo do chunk: parent ou child")

    @field_validator('relevance_score')
    @classmethod
    def validate_relevance_score_range(cls, v):
        """Valida que relevance_score está entre 0.0 e 1.0."""
        if v < 0.0 or v > 1.0:
            raise ValueError("relevance_score deve estar entre 0.0 e 1.0")
        return v

    @field_validator('chunk_type')
    @classmethod
    def validate_chunk_type(cls, v):
        """Valida que chunk_type é 'parent' ou 'child'."""
        allowed_types = {"parent", "child"}
        if v not in allowed_types:
            raise ValueError(f"chunk_type deve ser um de: {', '.join(allowed_types)}")
        return v


class QueryRequest(BaseModel):
    """Schema para requisição de consulta ao sistema RAG."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "qual é a capital da frança?",
                "top_k": 5,
                "filters": {"department": "legal", "year": 2024},
                "include_scores": True
            }
        }
    )

    query: str = Field(..., description="Consulta de busca textual")
    top_k: int = Field(default=3, description="Número de resultados a retornar")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Filtros de metadados")
    include_scores: bool = Field(default=False, description="Incluir scores de relevância")

    @field_validator('query')
    @classmethod
    def validate_query_not_empty(cls, v):
        """Valida que a query não é vazia."""
        if not v or not v.strip():
            raise ValueError("Query não pode ser vazia")
        return v.strip()

    @field_validator('top_k')
    @classmethod
    def validate_top_k_range(cls, v):
        """Valida que top_k está em range razoável."""
        if v <= 0:
            raise ValueError("top_k deve ser maior que 0")
        if v > 100:
            raise ValueError("top_k não pode ser maior que 100")
        return v


class QueryResponse(BaseModel):
    """Schema para resposta de consulta ao sistema RAG."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "qual é a capital da frança?",
                "contexts": [
                    {
                        "document_id": "doc_123",
                        "parent_id": "parent_doc_123_001",
                        "text": "Paris é a capital da França...",
                        "relevance_score": 0.95,
                        "metadata": {"source": "wikipedia", "language": "pt"},
                        "chunk_type": "parent"
                    }
                ],
                "total_results": 15,
                "processing_time_ms": 245.7,
                "search_type": "hybrid"
            }
        }
    )

    query: str = Field(..., description="Consulta original")
    contexts: list[RetrievedContext] = Field(..., description="Lista de contextos recuperados")
    total_results: int = Field(..., description="Número total de resultados encontrados")
    processing_time_ms: float = Field(..., description="Tempo de processamento em milissegundos")
    search_type: str = Field(default="hybrid", description="Tipo de busca: hybrid, vector, keyword")

    @field_validator('query')
    @classmethod
    def validate_query_not_empty(cls, v):
        """Valida que a query não é vazia."""
        if not v or not v.strip():
            raise ValueError("Query não pode ser vazia")
        return v.strip()

    @field_validator('contexts')
    @classmethod
    def validate_contexts_not_empty(cls, v):
        """Valida que contexts não é vazio."""
        if not v:
            raise ValueError("contexts não pode ser vazio")
        return v

    @field_validator('total_results')
    @classmethod
    def validate_total_results_consistent(cls, v, info: ValidationInfo):
        """Valida que total_results >= len(contexts)."""
        if 'contexts' in info.data and v < len(info.data['contexts']):
            raise ValueError("total_results não pode ser menor que o número de contexts retornados")
        return v

"""Schemas Pydantic para o Fisher Info."""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, validator
import re


class IngestRequest(BaseModel):
    """Schema para requisição de ingestão de documentos."""
    
    file_name: str = Field(..., description="Nome do arquivo")
    file_content: bytes = Field(..., description="Conteúdo binário do arquivo")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados do documento")
    
    @validator('file_name')
    def validate_file_name(cls, v):
        """Valida o nome do arquivo."""
        if not v.strip():
            raise ValueError("Nome do arquivo não pode ser vazio")
        
        # Verifica extensão permitida
        allowed_extensions = {'.pdf', '.txt', '.docx', '.md', '.html'}
        if not any(v.lower().endswith(ext) for ext in allowed_extensions):
            raise ValueError(f"Extensão não permitida. Use: {', '.join(allowed_extensions)}")
        
        return v
    
    @validator('file_content')
    def validate_file_size(cls, v):
        """Valida o tamanho do arquivo (máximo 50MB)."""
        max_size = 50 * 1024 * 1024  # 50MB
        if len(v) > max_size:
            raise ValueError(f"Arquivo muito grande. Tamanho máximo: {max_size / (1024*1024):.0f}MB")
        return v
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
            "example": {
                "file_name": "documento.pdf",
                "file_content": b"conteudo binario",
                "metadata": {"department": "legal", "author": "John Doe"}
            }
        }


class QueryRequest(BaseModel):
    """Schema para requisição de consulta ao sistema RAG."""
    
    query: str = Field(..., description="Consulta de busca textual")
    top_k: int = Field(default=3, description="Número de resultados a retornar")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Filtros de metadados")
    include_scores: bool = Field(default=False, description="Incluir scores de relevância")
    
    @validator('query')
    def validate_query_not_empty(cls, v):
        """Valida que a query não é vazia."""
        if not v or not v.strip():
            raise ValueError("Query não pode ser vazia")
        return v.strip()
    
    @validator('top_k')
    def validate_top_k_range(cls, v):
        """Valida que top_k está em range razoável."""
        if v <= 0:
            raise ValueError("top_k deve ser maior que 0")
        if v > 100:
            raise ValueError("top_k não pode ser maior que 100")
        return v
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
            "example": {
                "query": "qual é a capital da frança?",
                "top_k": 5,
                "filters": {"department": "legal", "year": 2024},
                "include_scores": True
            }
        }


class IngestResponse(BaseModel):
    """Schema para resposta da ingestão de documentos."""
    
    status: str = Field(..., description="Status da ingestão: success, partial, error")
    document_id: str = Field(..., description="ID único do documento ingerido")
    message: Optional[str] = Field(None, description="Mensagem descritiva do resultado")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Métricas da ingestão")
    errors: Optional[list[str]] = Field(None, description="Lista de erros se status='error'")
    
    @validator('status')
    def validate_status_values(cls, v):
        """Valida que status está em valores permitidos."""
        allowed_statuses = {"success", "partial", "error"}
        if v not in allowed_statuses:
            raise ValueError(f"Status deve ser um de: {', '.join(allowed_statuses)}")
        return v
    
    @validator('document_id')
    def validate_document_id_not_empty(cls, v):
        """Valida que document_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("document_id não pode ser vazio")
        return v.strip()
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
            "example": {
                "status": "success",
                "document_id": "doc_abc123",
                "message": "Documento processado com sucesso",
                "metrics": {
                    "parent_chunks_generated": 12,
                    "child_chunks_generated": 45,
                    "processing_time_ms": 1250.5
                },
                "errors": None
            }
        }


class RetrievedContext(BaseModel):
    """Schema para contexto recuperado em uma resposta de consulta."""
    
    document_id: str = Field(..., description="ID do documento original")
    parent_id: str = Field(..., description="ID do parent chunk")
    text: str = Field(..., description="Texto do contexto")
    relevance_score: float = Field(..., description="Score de relevância (0.0-1.0)")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Metadados do chunk")
    chunk_type: str = Field(default="parent", description="Tipo do chunk: parent ou child")
    
    @validator('relevance_score')
    def validate_relevance_score_range(cls, v):
        """Valida que relevance_score está entre 0.0 e 1.0."""
        if v < 0.0 or v > 1.0:
            raise ValueError("relevance_score deve estar entre 0.0 e 1.0")
        return v
    
    @validator('chunk_type')
    def validate_chunk_type(cls, v):
        """Valida que chunk_type é 'parent' ou 'child'."""
        allowed_types = {"parent", "child"}
        if v not in allowed_types:
            raise ValueError(f"chunk_type deve ser um de: {', '.join(allowed_types)}")
        return v
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
            "example": {
                "document_id": "doc_123",
                "parent_id": "parent_doc_123_001",
                "text": "Paris é a capital da França...",
                "relevance_score": 0.95,
                "metadata": {"source": "wikipedia", "language": "pt"},
                "chunk_type": "parent"
            }
        }


class QueryResponse(BaseModel):
    """Schema para resposta de consulta ao sistema RAG."""
    
    query: str = Field(..., description="Consulta original")
    contexts: list[RetrievedContext] = Field(..., description="Lista de contextos recuperados")
    total_results: int = Field(..., description="Número total de resultados encontrados")
    processing_time_ms: float = Field(..., description="Tempo de processamento em milissegundos")
    search_type: str = Field(default="hybrid", description="Tipo de busca: hybrid, vector, keyword")
    
    @validator('query')
    def validate_query_not_empty(cls, v):
        """Valida que a query não é vazia."""
        if not v or not v.strip():
            raise ValueError("Query não pode ser vazia")
        return v.strip()
    
    @validator('contexts')
    def validate_contexts_not_empty(cls, v):
        """Valida que contexts não é vazio."""
        if not v:
            raise ValueError("contexts não pode ser vazio")
        return v
    
    @validator('total_results')
    def validate_total_results_consistent(cls, v, values):
        """Valida que total_results >= len(contexts)."""
        if 'contexts' in values and v < len(values['contexts']):
            raise ValueError("total_results não pode ser menor que o número de contexts retornados")
        return v
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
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


class ParentChunk(BaseModel):
    """Schema para um parent chunk (700-800 tokens)."""
    
    document_id: str = Field(..., description="ID do documento original")
    chunk_id: str = Field(..., description="ID único do parent chunk")
    text: str = Field(..., description="Texto do parent chunk (700-800 tokens)")
    token_count: int = Field(..., description="Contagem de tokens no texto")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados do chunk")
    child_chunk_ids: list[str] = Field(default_factory=list, description="IDs dos child chunks associados")
    embedding_vector: Optional[list[float]] = Field(None, description="Vetor de embeddings (opcional)")
    
    @validator('document_id')
    def validate_document_id_not_empty(cls, v):
        """Valida que document_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("document_id não pode ser vazio")
        return v.strip()
    
    @validator('chunk_id')
    def validate_chunk_id_not_empty(cls, v):
        """Valida que chunk_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("chunk_id não pode ser vazio")
        return v.strip()
    
    @validator('text')
    def validate_text_not_empty(cls, v):
        """Valida que texto não é vazio."""
        if not v or not v.strip():
            raise ValueError("text não pode ser vazio")
        return v.strip()
    
    @validator('token_count')
    def validate_token_count_range(cls, v):
        """Valida que token_count está entre 700 e 800 tokens."""
        if v < 700:
            raise ValueError("token_count deve ser pelo menos 700 tokens")
        if v > 800:
            raise ValueError("token_count não pode exceder 800 tokens")
        return v
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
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


class ChildChunk(BaseModel):
    """Schema para um child chunk (150-250 tokens)."""
    
    parent_id: str = Field(..., description="ID do parent chunk associado")
    chunk_id: str = Field(..., description="ID único do child chunk")
    text: str = Field(..., description="Texto do child chunk (150-250 tokens)")
    token_count: int = Field(..., description="Contagem de tokens no texto")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados do chunk")
    embedding_vector: Optional[list[float]] = Field(None, description="Vetor de embeddings (opcional)")
    document_id: str = Field(..., description="ID do documento original (herdado do parent)")
    
    @validator('parent_id')
    def validate_parent_id_not_empty(cls, v):
        """Valida que parent_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("parent_id não pode ser vazio")
        return v.strip()
    
    @validator('chunk_id')
    def validate_chunk_id_not_empty(cls, v):
        """Valida que chunk_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("chunk_id não pode ser vazio")
        return v.strip()
    
    @validator('text')
    def validate_text_not_empty(cls, v):
        """Valida que texto não é vazio."""
        if not v or not v.strip():
            raise ValueError("text não pode ser vazio")
        return v.strip()
    
    @validator('token_count')
    def validate_token_count_range(cls, v):
        """Valida que token_count está entre 150 e 250 tokens."""
        if v < 150:
            raise ValueError("token_count deve ser pelo menos 150 tokens")
        if v > 250:
            raise ValueError("token_count não pode exceder 250 tokens")
        return v
    
    @validator('document_id')
    def validate_document_id_not_empty(cls, v):
        """Valida que document_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("document_id não pode ser vazio")
        return v.strip()
    
    class Config:
        """Configuração do modelo."""
        schema_extra = {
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


# Outros schemas serão implementados nos próximos ciclos TDD
# class EmbeddingResult(BaseModel): ...
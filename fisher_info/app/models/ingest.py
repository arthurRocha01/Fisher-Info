"""Schemas Pydantic para ingestão de documentos."""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, validator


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

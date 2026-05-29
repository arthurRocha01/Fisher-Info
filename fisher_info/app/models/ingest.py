"""Schemas Pydantic para ingestão de documentos."""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator, ConfigDict


class IngestRequest(BaseModel):
    """Schema para requisição de ingestão de documentos."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "file_name": "documento.pdf",
                "file_content": b"conteudo binario",
                "metadata": {"department": "legal", "author": "John Doe"}
            }
        }
    )

    file_name: str = Field(..., description="Nome do arquivo")
    file_content: bytes = Field(..., description="Conteúdo binário do arquivo")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadados do documento")

    @field_validator('file_name')
    @classmethod
    def validate_file_name(cls, v):
        """Valida o nome do arquivo."""
        if not v.strip():
            raise ValueError("Nome do arquivo não pode ser vazio")

        # Verifica extensão permitida
        allowed_extensions = {'.pdf', '.txt', '.docx', '.md', '.html'}
        if not any(v.lower().endswith(ext) for ext in allowed_extensions):
            raise ValueError(f"Extensão não permitida. Use: {', '.join(allowed_extensions)}")

        return v

    @field_validator('file_content')
    @classmethod
    def validate_file_size(cls, v):
        """Valida o tamanho do arquivo (máximo 50MB)."""
        max_size = 50 * 1024 * 1024  # 50MB
        if len(v) > max_size:
            raise ValueError(f"Arquivo muito grande. Tamanho máximo: {max_size / (1024*1024):.0f}MB")
        return v


class IngestResponse(BaseModel):
    """Schema para resposta da ingestão de documentos."""

    model_config = ConfigDict(
        json_schema_extra={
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
    )

    status: str = Field(..., description="Status da ingestão: success, partial, error")
    document_id: str = Field(..., description="ID único do documento ingerido")
    message: Optional[str] = Field(default=None, description="Mensagem descritiva do resultado")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Métricas da ingestão")
    errors: Optional[list[str]] = Field(default=None, description="Lista de erros se status='error'")

    @field_validator('status')
    @classmethod
    def validate_status_values(cls, v):
        """Valida que status está em valores permitidos."""
        allowed_statuses = {"success", "partial", "error"}
        if v not in allowed_statuses:
            raise ValueError(f"Status deve ser um de: {', '.join(allowed_statuses)}")
        return v

    @field_validator('document_id')
    @classmethod
    def validate_document_id_not_empty(cls, v):
        """Valida que document_id não é vazio."""
        if not v or not v.strip():
            raise ValueError("document_id não pode ser vazio")
        return v.strip()

# Fisher Info

Motor RAG (Retrieval-Augmented Generation) em dois estágios com estratégia de chunking **Parent-Child (Small-to-Big)**. Projetado para operar como uma API independente em rede local, fornecendo injeção de contexto qualificado para agentes de IA.

## Características Principais

- **Arquitetura Parent-Child:** Chunks pequenos para busca precisa + chunks grandes para contexto completo
- **Busca Híbrida:** Combinação de embeddings densos (OpenAI) e esparsos (BM25)
- **Reranking:** Refinamento de resultados com Cross-Encoder
- **Bare Metal:** Execução nativa no SO sem virtualização para máximo desempenho
- **API REST:** Interface simples via FastAPI

## Arquitetura

### Componentes
- **API:** FastAPI (Python 3.10+)
- **DocStore:** Redis (Parent Chunks)
- **VectorStore:** Qdrant (Child Chunks + busca híbrida)
- **Embeddings:** OpenAI API + BM25 local
- **Reranking:** Cross-Encoder (local ou API)

### Modelagem de Dados
- **Parent Chunks:** 700-800 tokens, armazenados no Redis
- **Child Chunks:** 150-250 tokens, armazenados no Qdrant com referência ao Parent

## Instalação

### Pré-requisitos
- Python 3.10+
- Redis Server (porta 6379)
- Qdrant (porta 6333)
- Chave da API OpenAI

### Instalação do Projeto
```bash
# Clone o repositório
git clone <repository-url>
cd fisher-info

# Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instale dependências
pip install -e ".[dev]"

# Configure variáveis de ambiente
cp .env.example .env
# Edite .env com suas configurações
```

### Configuração dos Bancos de Dados
```bash
# Redis (Linux)
sudo apt-get install redis-server
sudo systemctl start redis

# Qdrant (via Docker)
docker run -p 6333:6333 qdrant/qdrant
```

## Uso

### Inicialização do Serviço
```bash
uvicorn fisher_info.app.main:app --host 0.0.0.0 --port 8000 --reload
```

### API Endpoints

#### Ingestão de Documentos
```bash
curl -X POST "http://localhost:8000/v1/ingest" \
  -F "file=@documento.pdf" \
  -F "metadata={\"department\": \"legal\"}"
```

#### Consulta de Contexto
```bash
curl -X POST "http://localhost:8000/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Qual é a multa por quebra de sigilo?",
    "top_k": 3,
    "filters": {"department": "legal"}
  }'
```

#### Remoção de Documento
```bash
curl -X DELETE "http://localhost:8000/v1/documents/doc_123"
```

## Desenvolvimento

### Estrutura do Projeto
```
fisher_info/
├── app/
│   ├── main.py              # Inicialização FastAPI
│   ├── api/routers/         # Endpoints REST
│   ├── core/config.py       # Configuração
│   ├── db/                  # Wrappers Redis/Qdrant
│   ├── models/schemas.py    # Schemas Pydantic
│   ├── services/            # Lógica de negócio
│   └── utils/               # Utilitários
├── tests/                   # Testes unitários e integração
└── pyproject.toml          # Dependências e configuração
```

### Testes
```bash
# Todos os testes
pytest tests/

# Testes unitários
pytest tests/unit/

# Testes de integração
pytest tests/integration/

# Com cobertura
pytest tests/ --cov=fisher_info --cov-report=html
```

### Code Quality
```bash
# Formatação
black fisher_info/ tests/

# Linting
flake8 fisher_info/ tests/

# Type checking
mypy fisher_info/
```

## Documentação da API

Acesse `http://localhost:8000/docs` para documentação interativa da API (Swagger UI) ou `http://localhost:8000/redoc` para ReDoc.

## Performance

### Requisitos Mínimos
- **RAM:** 4GB (8GB recomendado)
- **CPU:** 4 cores
- **Armazenamento:** SSD recomendado

### Métricas Esperadas
- **Ingestão:** ~30s para documento de 50 páginas
- **Consulta:** < 2s
- **Memória:** < 2GB em uso normal

## Licença

MIT License - veja o arquivo [LICENSE](LICENSE) para detalhes.

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## Roadmap

- [ ] Suporte a mais formatos de documento
- [ ] Embeddings locais como alternativa à OpenAI
- [ ] Interface web de administração
- [ ] Backup/restore automatizado
- [ ] Monitoramento e métricas
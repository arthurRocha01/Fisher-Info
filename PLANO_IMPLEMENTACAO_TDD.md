# Fisher Info - Plano de Implementação com TDD

## Visão Geral
Implementação do motor RAG Parent-Child usando Test-Driven Development (TDD) seguindo ciclo RED-GREEN-REFACTOR.

## Princípios do TDD
1. **RED:** Escrever teste falhando primeiro
2. **GREEN:** Código mínimo para passar o teste
3. **REFACTOR:** Limpar código mantendo testes verdes
4. **NUNCA** escrever código antes do teste
5. **DELETAR** código se teste passar imediatamente

## Fases de Implementação

### FASE 1: Configuração do Ambiente (Dia 1)
**Objetivo:** Ambiente de desenvolvimento pronto com testes básicos

#### Etapa 1.1: Estrutura do Projeto
```
fisher_info/
├── .env.example
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── README.md
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_structure.py
└── fisher_info/
    ├── __init__.py
    └── app/
        ├── __init__.py
        └── main.py
```

**Testes TDD:**
1. `test_project_structure_exists()` - Verifica estrutura básica
2. `test_imports_work()` - Testa imports básicos

#### Etapa 1.2: Configuração de Dependências
- FastAPI, uvicorn, pydantic
- Redis client, Qdrant client
- OpenAI SDK, unstructured
- pytest, pytest-asyncio, pytest-cov

**Testes TDD:**
1. `test_requirements_installed()` - Verifica dependências
2. `test_environment_variables()` - Valida variáveis de ambiente

#### Etapa 1.3: Configuração de Banco de Dados Local
- Redis rodando na porta 6379
- Qdrant rodando na porta 6333
- Scripts de inicialização/parada

**Testes TDD:**
1. `test_redis_connection()` - Conexão básica com Redis
2. `test_qdrant_connection()` - Conexão básica com Qdrant

### FASE 2: Modelos de Dados e Schemas (Dia 2)
**Objetivo:** Definir contratos de dados com Pydantic

#### Etapa 2.1: Schemas de Entrada/Saída
- `IngestRequest`, `IngestResponse`
- `QueryRequest`, `QueryResponse`
- `DocumentMetadata`, `ChunkMetadata`

**Testes TDD:**
1. `test_ingest_request_validation()` - Validação de upload
2. `test_query_request_validation()` - Validação de consulta
3. `test_response_serialization()` - Serialização de respostas

#### Etapa 2.2: Modelos de Dados Internos
- `ParentChunk`, `ChildChunk`
- `EmbeddingResult`, `SearchResult`

**Testes TDD:**
1. `test_parent_chunk_creation()` - Criação de Parent Chunk
2. `test_child_chunk_creation()` - Criação de Child Chunk com parent_id

### FASE 3: Utilitários Core (Dia 3-4)
**Objetivo:** Implementar funcionalidades básicas

#### Etapa 3.1: Parsing de Documentos
- Extração de texto (PDF, DOCX, TXT)
- Limpeza e normalização

**Testes TDD:**
1. `test_pdf_text_extraction()` - Extração de PDF
2. `test_text_cleaning()` - Limpeza de texto
3. `test_unsupported_format()` - Tratamento de formato não suportado

#### Etapa 3.2: Chunking Parent-Child
- Algoritmo de divisão por tokens
- Overlap configurável
- Relacionamento Parent→Child

**Testes TDD:**
1. `test_parent_chunking()` - Divisão em chunks de 700-800 tokens
2. `test_child_chunking()` - Subdivisão em chunks de 150-250 tokens
3. `test_chunk_overlap()` - Verificação de overlap
4. `test_parent_child_mapping()` - Mapeamento correto de parent_id

#### Etapa 3.3: Geração de Hash
- SHA-256 para detecção de duplicidade
- Hash baseado em conteúdo + metadados

**Testes TDD:**
1. `test_hash_generation()` - Geração consistente de hash
2. `test_hash_collision_detection()` - Detecção de documentos idênticos

### FASE 4: Integrações Externas (Dia 5-6)
**Objetivo:** Conectar com serviços externos

#### Etapa 4.1: Embeddings com OpenAI
- Integração com text-embedding-3-small
- Cache local de embeddings
- Tratamento de erros e rate limiting

**Testes TDD:**
1. `test_openai_embedding_generation()` - Geração de embeddings
2. `test_embedding_cache()` - Cache de embeddings
3. `test_api_error_handling()` - Tratamento de erros da API

#### Etapa 4.2: BM25 Local
- Implementação do algoritmo BM25
- Geração de embeddings esparsos
- Otimização para CPU

**Testes TDD:**
1. `test_bm25_score_calculation()` - Cálculo de scores BM25
2. `test_sparse_embedding_generation()` - Geração de embeddings esparsos

#### Etapa 4.3: Cross-Encoder (Reranking)
- Integração com modelo local ou API
- Ordenação por relevância semântica

**Testes TDD:**
1. `test_reranking_scores()` - Cálculo de scores de reranking
2. `test_top_k_selection()` - Seleção dos top K resultados

### FASE 5: Camada de Banco de Dados (Dia 7-8)
**Objetivo:** Implementar wrappers para Redis e Qdrant

#### Etapa 5.1: Redis Client Wrapper
- Operações CRUD para Parent Chunks
- Transações com MSET/MGET
- Gestão de conexões

**Testes TDD:**
1. `test_redis_set_get()` - Operações básicas set/get
2. `test_redis_batch_operations()` - Operações em lote
3. `test_redis_connection_pool()` - Pool de conexões

#### Etapa 5.2: Qdrant Client Wrapper
- Criação de collections
- Upsert de pontos com vetores híbridos
- Busca híbrida com RRF
- Filtros por metadados

**Testes TDD:**
1. `test_qdrant_collection_management()` - Criação/remoção de collections
2. `test_qdrant_upsert_points()` - Inserção de pontos com vetores
3. `test_qdrant_hybrid_search()` - Busca híbrida densa+esparsa
4. `test_qdrant_filters()` - Filtragem por metadados

### FASE 6: Serviços de Negócio (Dia 9-10)
**Objetivo:** Implementar lógica de ingestão e retrieval

#### Etapa 6.1: Serviço de Ingestão
- Pipeline completo de ingestão
- Validação de duplicidade
- Processamento transacional

**Testes TDD:**
1. `test_ingestion_pipeline()` - Pipeline completo
2. `test_duplicate_detection()` - Detecção de duplicatas
3. `test_transactional_rollback()` - Rollback em caso de erro

#### Etapa 6.2: Serviço de Retrieval
- Pipeline completo de consulta
- Busca híbrida + reranking
- Deduplicação por parent_id

**Testes TDD:**
1. `test_retrieval_pipeline()` - Pipeline completo
2. `test_hybrid_search_combination()` - Combinação densa+esparsa
3. `test_reranking_improvement()` - Melhoria com reranking
4. `test_parent_deduplication()` - Deduplicação de parent chunks

### FASE 7: API Endpoints (Dia 11-12)
**Objetivo:** Expor funcionalidades via REST API

#### Etapa 7.1: Endpoint de Ingestão
- `POST /v1/ingest`
- Upload multipart/form-data
- Validação e processamento assíncrono

**Testes TDD:**
1. `test_ingest_endpoint_success()` - Upload bem-sucedido
2. `test_ingest_endpoint_validation()` - Validação de entrada
3. `test_ingest_endpoint_duplicate()` - Tratamento de duplicata

#### Etapa 7.2: Endpoint de Consulta
- `POST /v1/query`
- Consulta semântica
- Filtros e parâmetros

**Testes TDD:**
1. `test_query_endpoint_success()` - Consulta bem-sucedida
2. `test_query_endpoint_filters()` - Aplicação de filtros
3. `test_query_endpoint_top_k()` - Parâmetro top_k

#### Etapa 7.3: Endpoint de Gerenciamento
- `DELETE /v1/documents/{id}`
- Remoção de documentos e vetores

**Testes TDD:**
1. `test_delete_endpoint_success()` - Remoção bem-sucedida
2. `test_delete_endpoint_not_found()` - Documento não encontrado

### FASE 8: Integração e Otimização (Dia 13-14)
**Objetivo:** Testes de integração e otimizações

#### Etapa 8.1: Testes de Integração
- Testes end-to-end
- Performance testing
- Testes de carga básicos

**Testes TDD:**
1. `test_end_to_end_workflow()` - Fluxo completo ingestão+consulta
2. `test_concurrent_requests()` - Requisições concorrentes
3. `test_memory_usage()` - Monitoramento de uso de memória

#### Etapa 8.2: Otimizações
- Cache de embeddings
- Batch processing
- Connection pooling
- Query optimization

**Testes TDD:**
1. `test_embedding_cache_performance()` - Performance do cache
2. `test_batch_processing_efficiency()` - Eficiência do processamento em lote

#### Etapa 8.3: Monitoramento e Logs
- Logs estruturados
- Métricas de performance
- Health checks

**Testes TDD:**
1. `test_health_check_endpoint()` - Endpoint de health check
2. `test_metrics_collection()` - Coleta de métricas

### FASE 9: Documentação e Deploy (Dia 15)
**Objetivo:** Documentação final e preparação para produção

#### Etapa 9.1: Documentação
- README completo
- API documentation (OpenAPI/Swagger)
- Exemplos de uso
- Guia de troubleshooting

#### Etapa 9.2: Scripts de Deploy
- Scripts de inicialização
- Backup/restore
- Migration scripts

#### Etapa 9.3: Testes Finais
- Testes de aceitação
- Validação em ambiente similar à produção
- Performance benchmarking

## Cronograma Detalhado

### Semana 1 (Dias 1-5)
- **Dia 1:** Configuração do ambiente e estrutura
- **Dia 2:** Modelos de dados e schemas
- **Dia 3:** Parsing e chunking
- **Dia 4:** Integração OpenAI + BM25
- **Dia 5:** Wrappers de banco de dados

### Semana 2 (Dias 6-10)
- **Dia 6:** Serviço de ingestão
- **Dia 7:** Serviço de retrieval
- **Dia 8:** API endpoints
- **Dia 9:** Testes de integração
- **Dia 10:** Otimizações e cache

### Semana 3 (Dias 11-15)
- **Dia 11:** Monitoramento e logs
- **Dia 12:** Testes de performance
- **Dia 13:** Documentação técnica
- **Dia 14:** Scripts e automação
- **Dia 15:** Testes finais e validação

## Métricas de Qualidade

### Cobertura de Testes
- **Mínimo:** 90% de cobertura
- **Alvo:** 95%+ de cobertura
- **Testes por feature:** ≥ 3 testes unitários
- **Testes de integração:** ≥ 2 por fluxo principal

### Performance
- **Ingestão:** < 30 segundos para documento de 50 páginas
- **Consulta:** < 2 segundos para resposta
- **Memória:** < 2GB RAM em uso normal
- **Concorrência:** Suporte a 5+ requisições simultâneas

### Confiabilidade
- **Disponibilidade:** 99.9% em rede local
- **Durabilidade:** Zero perda de dados em falhas controladas
- **Consistência:** Dados sempre sincronizados entre Redis e Qdrant

## Checklist de Verificação TDD

### Antes de Cada Commit
- [ ] Teste escrito primeiro (RED)
- [ ] Teste falhou por motivo correto
- [ ] Código mínimo implementado (GREEN)
- [ ] Todos os testes passando
- [ ] Refatoração realizada se necessário
- [ ] Nenhum teste quebrado

### Ao Final de Cada Dia
- [ ] Todos os testes da fase implementados
- [ ] Cobertura de testes ≥ 90% para novos códigos
- [ ] Código revisado e limpo
- [ ] Documentação atualizada
- [ ] Próximos testes planejados

## Ferramentas e Comandos

### Comandos de Teste
```bash
# Testes unitários
pytest tests/unit/ -v --cov=fisher_info --cov-report=term-missing

# Testes de integração
pytest tests/integration/ -v

# Todos os testes
pytest tests/ -v --cov=fisher_info --cov-report=html

# Teste específico
pytest tests/unit/test_chunking.py::test_parent_chunking -v
```

### Comandos de Desenvolvimento
```bash
# Iniciar ambiente
make dev-start  # Redis + Qdrant

# Parar ambiente
make dev-stop

# Rodar linting
make lint

# Rodar type checking
make type-check
```

## Riscos e Mitigações

### Riscos Técnicos
1. **Performance de embeddings:** Cache local + batch processing
2. **Memória Redis/Qdrant:** Monitoramento + cleanup automático
3. **Dependência OpenAI:** Fallback para modelo local opcional

### Riscos de Processo
1. **Atrasos no TDD:** Pair programming virtual + revisões diárias
2. **Complexidade de testes:** Foco em testes de integração realistas
3. **Mudanças de requisitos:** Design flexível + testes comportamentais

## Próximos Passos Imediatos

1. **Hoje:** Criar estrutura básica do projeto
2. **Amanhã:** Implementar primeiros testes TDD (schemas)
3. **Seguinte:** Configurar ambiente de desenvolvimento completo

Este plano será atualizado conforme o progresso da implementação.
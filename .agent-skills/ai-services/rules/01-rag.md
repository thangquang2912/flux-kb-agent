# Rule: RAG Pipeline

> Part of: [`ai-service.md`](../ai-service.md)
> Applies to: `ai-services/app/rag/**`

---

## The rule

The RAG pipeline is split into clearly separated stages. Each stage is its own class/function — never one monolithic function that does chunking + embedding + retrieval + generation all at once.

## Pipeline stages

```
User query
    │
    ▼
1. QueryPreprocessor    <- normalize, detect language, extract intent
    │
    ▼
2. Retriever            <- embed query, search vector store, return top-k chunks
    │
    ▼
3. ContextBuilder       <- re-rank, filter, format retrieved chunks into prompt context
    │
    ▼
4. Generator            <- call LLM with system prompt + context + user query
    │
    ▼
5. ResponsePostprocessor <- parse, validate, format LLM output
```

## File layout

```
app/rag/
├── router.py          <- FastAPI router, thin handlers only
├── service.py         <- orchestrates the pipeline stages
├── pipeline.py        <- RAGPipeline class wiring all stages together
├── retriever.py       <- vector store interaction (embed + search)
├── generator.py       <- LLM call wrapper
├── preprocessor.py    <- query preprocessing
├── schemas.py         <- Pydantic request/response schemas
└── prompts/
    ├── system.txt     <- system prompt template
    └── rag.txt        <- RAG context injection prompt template
```

## Key conventions

### Configuration — read from env, never hardcoded

```python
# core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str
    embedding_model: str = "text-embedding-3-small"
    llm_model: str = "gpt-4o-mini"
    vector_store_url: str
    top_k_retrieval: int = 5
    similarity_threshold: float = 0.75

    class Config:
        env_file = ".env"

settings = Settings()
```

### Prompts — in files, not inline strings

```python
# ❌ prompt hardcoded inline
prompt = f"You are a helpful assistant. Context: {context}. Answer: {query}"

# ✅ prompt loaded from file
from pathlib import Path
SYSTEM_PROMPT = Path("app/rag/prompts/system.txt").read_text()
RAG_PROMPT    = Path("app/rag/prompts/rag.txt").read_text()
```

### Service orchestrates, does not implement

```python
# rag/service.py
class RAGService:
    def __init__(self, pipeline: RAGPipeline) -> None:
        self._pipeline = pipeline

    async def answer(self, request: RAGRequest) -> RAGResponse:
        result = await self._pipeline.run(request.query, request.session_id)
        return RAGResponse(answer=result.text, sources=result.sources)
```

### Router stays thin

```python
# rag/router.py
router = APIRouter(prefix="/rag", tags=["rag"])

@router.post("/query", response_model=RAGResponse)
async def query_rag(
    request: RAGRequest,
    service: RAGService = Depends(get_rag_service),
) -> RAGResponse:
    return await service.answer(request)
```

## Anti-patterns

```python
# ❌ entire pipeline inline in one function
async def answer(query: str):
    embedding = openai.embed(query)          # retrieval
    chunks = vector_store.search(embedding)  # retrieval
    prompt = f"Context: {chunks}\n{query}"  # context building + prompt inline
    response = openai.chat(prompt)           # generation
    return response

# ❌ API key hardcoded
openai.api_key = "sk-abc123..."

# ❌ prompt string inside the code
system_prompt = "You are a helpful AI assistant for this project..."
```

## Checklist

- [ ] Each pipeline stage is a separate class/function — not one monolithic function
- [ ] LLM model names, API keys, top-k, thresholds all read from `core/config.py` / env
- [ ] Prompt templates in `prompts/*.txt` files — not inline strings
- [ ] Router handlers are thin — delegate everything to `RAGService`
- [ ] Retrieved sources are included in the response for traceability
- [ ] New retrieval or generation logic has a corresponding test in `tests/rag/`

# RAG Study Demo

A local Python retrieval-augmented generation (RAG) demo. It answers questions over an included set of original study notes, shows the retrieved passages with BM25 relevance scores, and returns a grounded answer with citations.

The default path needs no API keys. If `OPENAI_API_KEY` is set, the app can call an OpenAI-compatible chat completions endpoint and still falls back to extractive synthesis if that call fails.

## What is included

The sample knowledge base contains original notes on:

- Security management
- Cloud governance for cloud platforms such as AWS
- Exam-prep and knowledge-base design concepts used while building CPP Mastermind

The notes are study material for this demo. They are not certification exam items, and they do not report product metrics.

## Architecture

```
data/documents/          Sample markdown notes
rag_demo/loader.py       Load .md and .txt files
rag_demo/chunker.py      Heading-aware overlapping chunks
rag_demo/retrieval.py    Local BM25 ranking
rag_demo/synthesis.py    Extractive grounded answers with citations
rag_demo/llm.py          Optional OpenAI-compatible generator
rag_demo/pipeline.py     Load → chunk → retrieve → synthesize
rag_demo/app.py          FastAPI UI and JSON API
rag_demo/static/         HTML, CSS, and JavaScript interface
tests/                   Pytest unit and API tests
```

Request flow:

1. The loader reads the sample documents.
2. The chunker splits each document by heading and paragraph, with overlap.
3. A question is tokenized and scored against every chunk with Okapi BM25.
4. The top chunks are returned with scores.
5. The synthesizer writes an answer from those chunks. Without an LLM key, it extracts the most relevant sentences and cites them as `[1]`, `[2]`, and so on.

## Requirements

- Python 3.10 or later
- The packages in `requirements.txt`

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional LLM configuration:

```bash
cp .env.example .env
# Export variables in your shell if you want the optional LLM path.
export OPENAI_API_KEY=your-key
export OPENAI_BASE_URL=https://api.openai.com/v1
export OPENAI_MODEL=gpt-4o-mini
```

Do not commit `.env` or API keys. The demo runs without them.

## Run the web UI

```bash
source .venv/bin/activate
uvicorn rag_demo.app:app --host 127.0.0.1 --port 8000
```

Or:

```bash
python -m rag_demo
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). Ask a question, then inspect the grounded answer, citations, and retrieved chunks with scores.

## JSON API

Health:

```bash
curl http://127.0.0.1:8000/api/health
```

Example response:

```json
{
  "status": "ok",
  "version": "1.0.0",
  "documents": 3,
  "chunks": 28,
  "llm_enabled": false,
  "retriever": "bm25"
}
```

The chunk count depends on the current notes and chunk settings.

Query:

```bash
curl -X POST http://127.0.0.1:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How does least privilege support a security management program?"}'
```

The response includes `question`, `answer`, `generator` (`extractive`, `llm`, or `none`), `citations`, and `sources` with relevance scores.

## Run tests

```bash
source .venv/bin/activate
pytest
```

The tests cover document loading, chunking, BM25 ranking, extractive and fallback synthesis, the optional LLM client with a mocked HTTP transport, and the FastAPI health, query, and UI routes.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `RAG_DATA_DIR` | `data/documents` | Directory of `.md` and `.txt` notes |
| `RAG_TOP_K` | `4` | Number of chunks to retrieve |
| `RAG_CHUNK_SIZE` | `700` | Target chunk length in characters |
| `RAG_CHUNK_OVERLAP` | `120` | Overlap retained between chunks |
| `OPENAI_API_KEY` | unset | Enables the optional LLM generator |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | OpenAI-compatible API base URL |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat model name |
| `OPENAI_TIMEOUT_SECONDS` | `30` | LLM HTTP timeout |

## License

This repository is a demonstration project. Sample notes are original educational text written for the demo.

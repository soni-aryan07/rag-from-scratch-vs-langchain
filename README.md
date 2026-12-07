# RAG From Scratch vs. LangChain

A side by side comparison of two Retrieval-Augmented Generation (RAG) pipelines built for the same knowledge base, one using LangChain, and one built from scratch with custom chunking, query rewriting, and LLM based reranking. Both are evaluated on the same test set so the numbers are directly comparable.

> The company used throughout ("NimbusFreight Technologies") is a fictional entity created for this project, along with its knowledge base of internal documents.

## Results

| Metric | LangChain | From Scratch |
|---|---|---|
| MRR | 0.81 | 0.93 |
| nDCG | 0.78 | 0.92 |
| Keyword Coverage | 96.95% | 96.54% |
| Answer Accuracy | 4.95/5 | 4.93/5 |
| Answer Completeness | 4.80/5 | 4.83/5 |
| Answer Relevance | 4.33/5 | 4.39/5 |

Retrieval quality improved substantially in the from scratch pipeline (MRR +0.12, nDCG +0.14). Answer quality stayed roughly flat across both, the small differences are within normal run to run variance for an LLM as judge setup, not a meaningful regression.

This is the more interesting finding than "framework X beats framework Y": better retrieval doesn't automatically translate into better final answers once a baseline is already retrieving good context. See [Key Learnings](#key-learnings) below.

## What's Different Between the Two Pipelines

| | LangChain (`rag/`) | From Scratch (`pro_rag/`) |
|---|---|---|
| Chunking | `RecursiveCharacterTextSplitter` (fixed size + overlap) | LLM generated chunks with headline, summary, and original text per chunk |
| Retrieval | Vector search only | Vector search plus LLM query rewriting, merged across original and rewritten queries |
| Reranking | None | LLM based reranker re-sorts merged results by relevance |
| Vector store | Chroma (via `langchain-chroma`) | Chroma (direct client) |
| Embeddings | `text-embedding-3-large` | `text-embedding-3-large` |

## Setup

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

```bash
git clone https://github.com/<soni-aryan07>/rag-from-scratch-vs-langchain.git
cd rag-from-scratch-vs-langchain
uv sync
cp .env.example .env   # add your OPENAI_API_KEY and any other required keys
```

## Usage

**1. Ingest the knowledge base** into whichever pipeline you want to test:
```bash
uv run pro_rag/ingest.py
# or
uv run rag/ingest.py
```

**2. Run the chat UI:**
```bash
uv run app.py
```
By default `app.py` uses the from scratch pipeline (`pro_rag`). Swap the import at the top of the file to `rag.answer` to chat against the LangChain version instead.

**3. Run the evaluation dashboard:**
```bash
uv run evaluator.py
```
This opens a Gradio dashboard with two tabs, Retrieval Evaluation (MRR, nDCG, keyword coverage) and Answer Evaluation (accuracy, completeness, relevance), each broken down by question category.

## Key Learnings

- Query rewriting and reranking meaningfully improved retrieval precision (MRR 0.81 to 0.93), by surfacing semantic variants the original query missed and re-sorting for relevance.
- Better retrieval has diminishing returns on answer quality once the LLM already has good enough context. Once answer accuracy is in the mid 4s out of 5, further retrieval gains show up in retrieval metrics but not necessarily in the final graded answer.
- Evaluation should separate retrieval quality from answer quality. They can, and did, diverge here, a pipeline can get meaningfully better at finding the right chunks without producing meaningfully "better" final answers.

## Tech Stack

Python, OpenAI (`text-embedding-3-large`), Chroma, LangChain (`langchain-chroma`, `langchain-openai`, `langchain-text-splitters`, `langchain-community`), LiteLLM, Pydantic, Gradio, Pandas, uv

## Credits

Pipeline design and evaluation metrics (MRR, nDCG) based on Ed Donner's LLM Engineering course. The knowledge base, test set, comparison and findings are my own.

## License

MIT

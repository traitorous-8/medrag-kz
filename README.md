# ⚕️ MedRAG KZ — Медицинский Регулятор ИИ

**MedRAG KZ** is a production-ready Retrieval-Augmented Generation (RAG) assistant for Kazakhstani pharmaceutical and medical regulatory documents. It lets you upload official PDF documents and ask questions in Russian, Kazakh, or English — with cited answers grounded in the actual text.

---

## Features

- **PDF Ingestion** — PyMuPDF with full Cyrillic support, SHA-256 deduplication
- **Smart Chunking** — RecursiveCharacterTextSplitter (800 chars, 150 overlap)
- **MMR Retrieval** — Maximum Marginal Relevance (k=5, fetch_k=20) for diverse, relevant context
- **Conversational Memory** — Sliding window (6 turns) via ConversationBufferWindowMemory
- **Source Citations** — Every answer links back to filename + page number
- **Multilingual** — Responds in the language of the question (RU / KZ / EN)
- **Dark UI** — IBM Plex fonts, dark navy theme, cyan accents, animated stat cards

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

### 3. In the browser

1. Paste your **OpenAI API key** in the sidebar (starts with `sk-`)
2. Upload one or more **PDF files** (regulatory documents, orders, guidelines)
3. Click **"Индексировать документы"** to embed and store them
4. Type a question in the chat input and press **"Отправить"**

---

## File Structure

```
medrag-kz/
├── app.py            # Streamlit UI — all visual components & chat loop
├── rag_pipeline.py   # PDF ingestion, ChromaDB, RAG chain construction
├── requirements.txt  # Python dependencies
├── README.md         # This file
└── chroma_db/        # Auto-created: persistent vector store
```

---

## Configuration

| Parameter | Value | Location |
|-----------|-------|----------|
| LLM model | `gpt-4o-mini` | `rag_pipeline.py` |
| Embedding model | `text-embedding-3-small` | `rag_pipeline.py` |
| Chunk size | 800 chars | `rag_pipeline.py` |
| Chunk overlap | 150 chars | `rag_pipeline.py` |
| MMR k | 5 | `rag_pipeline.py` |
| MMR fetch_k | 20 | `rag_pipeline.py` |
| MMR lambda | 0.7 | `rag_pipeline.py` |
| Memory window | 6 turns | `rag_pipeline.py` |
| ChromaDB path | `./chroma_db` | `rag_pipeline.py` |

---

## Notes

- The API key is entered **at runtime** in the UI — no `.env` file needed.
- Already-indexed documents are **skipped automatically** (hash-based dedup).
- ChromaDB data persists between sessions in `./chroma_db/`.
- To reset the knowledge base, delete the `chroma_db/` directory.

---

## Tech Stack

| Component | Library |
|-----------|---------|
| LLM | OpenAI GPT-4o-mini via LangChain |
| Embeddings | OpenAI text-embedding-3-small |
| Vector Store | ChromaDB (persistent) |
| PDF Parsing | PyMuPDF (fitz) |
| RAG Framework | LangChain 0.3 |
| UI | Streamlit 1.38 |

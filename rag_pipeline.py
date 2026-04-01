"""
MedRAG KZ — RAG Pipeline
Handles PDF ingestion, embedding, ChromaDB storage, and conversational retrieval.

Compatible with: langchain>=1.0, langchain-classic>=1.0, langchain-community>=0.3,
                 chromadb>=1.0, openai>=1.45, pymupdf>=1.24
"""

import hashlib
import logging
from typing import Optional

import fitz  # PyMuPDF
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferWindowMemory
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_core.prompts import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
    SystemMessagePromptTemplate,
)
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── Configuration ────────────────────────────────────────────────────────────
CHROMA_DIR = "./chroma_db"
COLLECTION_NAME = "medrag_kz"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
MMR_K = 5
MMR_FETCH_K = 20
MMR_LAMBDA = 0.7
MEMORY_K = 6

SYSTEM_PROMPT = """Вы — экспертный ИИ-ассистент по казахстанскому фармацевтическому \
и медицинскому законодательству. Ваша задача — давать точные, обоснованные ответы \
ИСКЛЮЧИТЕЛЬНО на основе предоставленного контекста из официальных документов.

Правила:
1. Отвечайте ТОЛЬКО на основе предоставленного контекста. Если ответа нет в контексте, \
явно сообщите об этом.
2. Всегда указывайте источники: название файла и номер страницы для каждого факта.
3. Отвечайте на языке вопроса пользователя (казахский, русский или английский).
4. Цитируйте нормативные акты, статьи и пункты, когда это уместно.
5. Если информация противоречива между источниками, укажите на это.
6. Не добавляйте информацию из общих знаний — только из контекста.

Контекст из документов:
{context}"""


# ── Utility ──────────────────────────────────────────────────────────────────

def compute_file_hash(file_bytes: bytes) -> str:
    """Return SHA-256 hex digest of file bytes."""
    return hashlib.sha256(file_bytes).hexdigest()


# ── PDF Extraction ────────────────────────────────────────────────────────────

def extract_text_from_pdf(file_bytes: bytes, filename: str) -> list[Document]:
    """
    Extract text from a PDF using PyMuPDF with proper Cyrillic support.
    Returns one LangChain Document per page (non-empty pages only).
    """
    documents: list[Document] = []
    file_hash = compute_file_hash(file_bytes)

    try:
        pdf = fitz.open(stream=file_bytes, filetype="pdf")
        for page_num in range(len(pdf)):
            page = pdf[page_num]
            text = page.get_text(
                "text",
                flags=fitz.TEXT_PRESERVE_LIGATURES | fitz.TEXT_PRESERVE_WHITESPACE,
            ).strip()
            if not text:
                continue
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "filename": filename,
                        "page": page_num + 1,
                        "file_hash": file_hash,
                        "source": f"{filename} (стр. {page_num + 1})",
                    },
                )
            )
        pdf.close()
        logger.info("Extracted %d pages from '%s'", len(documents), filename)
    except Exception as exc:
        logger.error("Failed to parse '%s': %s", filename, exc)
        raise

    return documents


# ── Chunking ──────────────────────────────────────────────────────────────────

def chunk_documents(documents: list[Document]) -> list[Document]:
    """Split page-level documents into overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    logger.info("Created %d chunks from %d pages", len(chunks), len(documents))
    return chunks


# ── Vector Store ──────────────────────────────────────────────────────────────

def get_vectorstore(api_key: str) -> Chroma:
    """Return the persistent ChromaDB vector store (creates if absent)."""
    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=api_key,
    )
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )


def get_indexed_hashes(vectorstore: Chroma) -> set[str]:
    """Return all file hashes already stored in ChromaDB for deduplication."""
    try:
        results = vectorstore.get(include=["metadatas"])
        return {
            m.get("file_hash", "")
            for m in (results.get("metadatas") or [])
            if m and m.get("file_hash")
        }
    except Exception:
        return set()


# ── Ingestion ─────────────────────────────────────────────────────────────────

def ingest_pdfs(
    files: list[tuple[str, bytes]],
    api_key: str,
    progress_callback=None,
) -> dict:
    """
    Ingest (filename, file_bytes) pairs into ChromaDB.
    Skips already-indexed files (hash deduplication).
    Returns a summary dict: {ingested, skipped, new_chunks}.
    """
    vectorstore = get_vectorstore(api_key)
    indexed_hashes = get_indexed_hashes(vectorstore)

    total_new_chunks = 0
    skipped: list[str] = []
    ingested: list[str] = []

    for idx, (filename, file_bytes) in enumerate(files):
        if progress_callback:
            progress_callback(idx, len(files), filename)

        file_hash = compute_file_hash(file_bytes)
        if file_hash in indexed_hashes:
            logger.info("Skipping already-indexed file: %s", filename)
            skipped.append(filename)
            continue

        try:
            pages = extract_text_from_pdf(file_bytes, filename)
            chunks = chunk_documents(pages)
            if not chunks:
                logger.warning("No text extracted from '%s'", filename)
                continue

            vectorstore.add_documents(chunks)
            total_new_chunks += len(chunks)
            ingested.append(filename)
            indexed_hashes.add(file_hash)
            logger.info("Indexed '%s': %d chunks", filename, len(chunks))
        except Exception as exc:
            logger.error("Error ingesting '%s': %s", filename, exc)

    return {"ingested": ingested, "skipped": skipped, "new_chunks": total_new_chunks}


# ── Statistics ────────────────────────────────────────────────────────────────

def get_collection_stats(api_key: str) -> dict:
    """Return counts of documents, pages, and chunks in the vector store."""
    try:
        vectorstore = get_vectorstore(api_key)
        results = vectorstore.get(include=["metadatas"])
        metadatas = results.get("metadatas") or []

        filenames: set[str] = set()
        pages: set[tuple] = set()

        for m in metadatas:
            if not m:
                continue
            fn = m.get("filename")
            pg = m.get("page")
            if fn:
                filenames.add(fn)
            if fn and pg:
                pages.add((fn, pg))

        return {
            "total_docs": len(filenames),
            "total_pages": len(pages),
            "total_chunks": len(metadatas),
            "filenames": sorted(filenames),
        }
    except Exception as exc:
        logger.error("Could not read collection stats: %s", exc)
        return {"total_docs": 0, "total_pages": 0, "total_chunks": 0, "filenames": []}


# ── RAG Chain ─────────────────────────────────────────────────────────────────

def build_rag_chain(
    api_key: str,
    memory: Optional[ConversationBufferWindowMemory] = None,
):
    """
    Build a ConversationalRetrievalChain with:
    - MMR retriever (k=5, fetch_k=20, lambda_mult=0.7)
    - Sliding-window memory (k=6)
    - Russian system prompt instructing citation of sources
    """
    vectorstore = get_vectorstore(api_key)

    retriever = vectorstore.as_retriever(
        search_type="mmr",
        search_kwargs={
            "k": MMR_K,
            "fetch_k": MMR_FETCH_K,
            "lambda_mult": MMR_LAMBDA,
        },
    )

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        openai_api_key=api_key,
        temperature=0.1,
    )

    if memory is None:
        memory = ConversationBufferWindowMemory(
            k=MEMORY_K,
            memory_key="chat_history",
            return_messages=True,
            output_key="answer",
        )

    prompt = ChatPromptTemplate.from_messages(
        [
            SystemMessagePromptTemplate.from_template(SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="chat_history"),
            HumanMessagePromptTemplate.from_template("{question}"),
        ]
    )

    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        output_key="answer",
        combine_docs_chain_kwargs={"prompt": prompt},
        verbose=False,
    )

    return chain, memory

"""FAISS RAG engine using OpenAI text-embedding-3-small and DeepSeek deepseek-chat."""

from __future__ import annotations

import os
from collections.abc import Iterator
from dataclasses import dataclass

# Needed on Windows when PyTorch/NumPy/FAISS ship duplicate OpenMP runtimes.
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ehs_document import DOCUMENT_TITLE, EHS_PAGES

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "deepseek-chat"

SYSTEM_PROMPT = """You are SafePulse EHS Assistant, a strict document-grounded RAG assistant for Environmental, Health, and Safety (EHS) Incident Reporting.

RULES:
1. Answer the user's question ONLY using the provided DOCUMENT EXCERPTS.
2. Do NOT use outside knowledge, assumptions, or extrapolate beyond what is explicitly written in the excerpts.
3. Cite the page number inline for every factual claim using [Page X] (for example, [Page 1] or [Page 2]).
4. If the excerpts do not contain enough information to answer the question, reply clearly:
   "I cannot find that information in the SafePulse EHS Incident Reporting manual."
   Do not guess or fabricate details."""

HUMAN_PROMPT = """DOCUMENT EXCERPTS:
{context}

USER QUESTION:
{question}"""


@dataclass(frozen=True)
class RetrievedChunk:
    """Retrieved document excerpt with metadata and FAISS distance score."""

    chunk_id: str
    page_number: int
    page_title: str
    section: str
    score: float
    content: str


def _read_streamlit_secret(name: str) -> str:
    """Safely read a secret from st.secrets without crashing if secrets.toml is absent."""
    try:
        import streamlit as st

        if name in st.secrets:
            return str(st.secrets[name]).strip()
    except Exception:
        # Locally or outside Streamlit runtime, secrets.toml may not exist.
        pass
    return ""


def resolve_api_keys() -> tuple[str, str]:
    """Return (openai_api_key, deepseek_api_key) from st.secrets, .env, or environment."""
    load_dotenv(override=False)

    openai_key = _read_streamlit_secret("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY", "").strip()
    deepseek_key = (
        _read_streamlit_secret("DEEPSEEK_API_KEY") or os.getenv("DEEPSEEK_API_KEY", "").strip()
    )
    if deepseek_key == "your_deepseek_api_key_here":
        deepseek_key = ""

    return openai_key, deepseek_key


def build_document_chunks(chunk_size: int = 750, chunk_overlap: int = 120) -> list[Document]:
    """Split the hardcoded 3-page EHS document into metadata-tagged LangChain Documents."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[Document] = []
    for page in EHS_PAGES:
        page_doc = Document(
            page_content=page.content,
            metadata={
                "source": DOCUMENT_TITLE,
                "page_number": page.page_number,
                "page_title": page.title,
                "section": page.section,
            },
        )
        split_docs = splitter.split_documents([page_doc])
        for idx, doc in enumerate(split_docs, start=1):
            doc.metadata["chunk_id"] = f"P{page.page_number}-C{idx}"
            chunks.append(doc)
    return chunks


def build_faiss_index(
    openai_api_key: str,
    chunk_size: int = 750,
    chunk_overlap: int = 120,
) -> tuple[FAISS, list[Document]]:
    """Embed all chunks with text-embedding-3-small and build an in-memory FAISS index."""
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is required to build the FAISS embeddings index.")

    chunks = build_document_chunks(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL, api_key=openai_api_key)
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore, chunks


def retrieve_chunks(vectorstore: FAISS, query: str, k: int = 4) -> list[RetrievedChunk]:
    """Retrieve the top-k most similar chunks with L2 distance scores."""
    results = vectorstore.similarity_search_with_score(query, k=k)
    retrieved: list[RetrievedChunk] = []
    for doc, score in results:
        retrieved.append(
            RetrievedChunk(
                chunk_id=str(doc.metadata.get("chunk_id", "unknown")),
                page_number=int(doc.metadata.get("page_number", 0)),
                page_title=str(doc.metadata.get("page_title", "")),
                section=str(doc.metadata.get("section", "")),
                score=float(score),
                content=doc.page_content,
            )
        )
    return retrieved


def format_context(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks into a labeled context block for the LLM prompt."""
    blocks = []
    for chunk in chunks:
        header = f"[Page {chunk.page_number} | {chunk.chunk_id} | {chunk.section}]"
        blocks.append(f"{header}\n{chunk.content}")
    return "\n\n---\n\n".join(blocks)


def stream_grounded_answer(
    question: str,
    chunks: list[RetrievedChunk],
    deepseek_api_key: str,
    temperature: float = 0.0,
) -> Iterator[str]:
    """Stream a strictly context-grounded response from deepseek-chat."""
    if not deepseek_api_key:
        raise ValueError("DEEPSEEK_API_KEY is required to generate responses with deepseek-chat.")

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", HUMAN_PROMPT),
        ]
    )
    llm = ChatDeepSeek(
        model=CHAT_MODEL,
        temperature=temperature,
        max_tokens=800,
        api_key=deepseek_api_key,
    )
    chain = prompt | llm | StrOutputParser()
    return chain.stream(
        {
            "context": format_context(chunks),
            "question": question,
        }
    )

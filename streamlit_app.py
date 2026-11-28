"""Streamlit RAG Chatbot for SaaS Environmental, Health & Safety (EHS) Incident Reporting."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from ehs_document import DOCUMENT_TITLE, EHS_PAGES, SUGGESTED_QUESTIONS
from rag_engine import (
    CHAT_MODEL,
    EMBEDDING_MODEL,
    RetrievedChunk,
    build_faiss_index,
    resolve_api_keys,
    retrieve_chunks,
    stream_grounded_answer,
)

st.set_page_config(
    page_title="SafePulse EHS — Incident Reporting RAG",
    page_icon=":material/health_and_safety:",
    layout="wide",
)

# Initialize per-session chat history in one place.
st.session_state.setdefault("messages", [])


@st.cache_resource(
    max_entries=4,
    show_spinner="Indexing 3-page EHS manual into FAISS with OpenAI embeddings...",
)
def get_vectorstore_and_chunks(openai_key: str):
    """Build and cache the FAISS vector store across reruns and sessions."""
    return build_faiss_index(openai_api_key=openai_key)


def render_grounding_sources(sources: list[dict[str, object]]) -> None:
    """Render the exact retrieved FAISS chunks so users can verify grounding."""
    if not sources:
        return
    with st.expander(
        f"Verify grounding: {len(sources)} retrieved document excerpts",
        icon=":material/fact_check:",
    ):
        for src in sources:
            with st.container(border=True):
                st.markdown(
                    f"**Page {src['page_number']}** · `{src['chunk_id']}` · "
                    f"{src['section']} · L2 distance: `{src['score']:.4f}`"
                )
                st.caption(str(src["page_title"]))
                st.text(str(src["content"]))


env_openai_key, env_deepseek_key = resolve_api_keys()

with st.sidebar:
    st.subheader("SafePulse EHS RAG", anchor=False)
    st.caption("SaaS Environmental, Health & Safety Incident Reporting assistant")

    with st.container(border=True):
        st.markdown("**API keys**")
        entered_openai_key = st.text_input(
            "OpenAI API key",
            type="password",
            placeholder="sk-... (optional if set in secrets/.env)",
            key="openai_api_key_input",
            help="Used for text-embedding-3-small. Overrides secrets/.env when entered.",
        ).strip()
        entered_deepseek_key = st.text_input(
            "DeepSeek API key",
            type="password",
            placeholder="sk-... (optional if set in secrets/.env)",
            key="deepseek_api_key_input",
            help="Used for deepseek-chat. Overrides secrets/.env when entered.",
        ).strip()

    openai_key = entered_openai_key or env_openai_key
    deepseek_key = entered_deepseek_key or env_deepseek_key
    keys_ready = bool(openai_key and deepseek_key)

    with st.container(border=True):
        st.markdown("**Model stack**")
        st.caption(f"LLM: `{CHAT_MODEL}`")
        st.caption(f"Embeddings: `{EMBEDDING_MODEL}`")
        st.caption("Vector store: `FAISS` (in-memory)")

    if keys_ready:
        source_label = (
            "sidebar input"
            if (entered_openai_key or entered_deepseek_key)
            else "secrets / .env"
        )
        st.success(f"API keys ready ({source_label})", icon=":material/check_circle:")
    else:
        missing = []
        if not openai_key:
            missing.append("`OPENAI_API_KEY`")
        if not deepseek_key:
            missing.append("`DEEPSEEK_API_KEY`")
        st.error(
            f"Missing {', '.join(missing)}. Enter them above, or set them in `.streamlit/secrets.toml` / `.env`.",
            title="Configuration required",
        )

    top_k = st.slider(
        "Retrieved chunks (top-k)",
        min_value=1,
        max_value=6,
        value=4,
        key="top_k",
        help="Number of FAISS document chunks passed as context to deepseek-chat.",
    )

    if st.button(
        "Clear conversation",
        icon=":material/delete_sweep:",
        width="stretch",
        key="clear_chat",
        disabled=not st.session_state.messages,
    ):
        st.session_state.messages = []
        st.rerun()

st.title("SafePulse EHS Incident Reporting Assistant", anchor=False)
st.caption(
    "Answers are strictly grounded in the 3-page SafePulse EHS Incident Reporting manual. "
    "Inspect retrieved excerpts under each answer or browse the full manual in the Document explorer tab."
)

if not keys_ready:
    st.info(
        "Enter your `OPENAI_API_KEY` (for `text-embedding-3-small`) and "
        "`DEEPSEEK_API_KEY` (for `deepseek-chat`) in the sidebar, or configure them in "
        "`.streamlit/secrets.toml`, `.env`, or Streamlit Community Cloud Secrets.",
        title="Waiting for API credentials",
        icon=":material/key:",
    )
    st.stop()

try:
    vectorstore, indexed_chunks = get_vectorstore_and_chunks(openai_key)
except Exception as exc:
    st.error(f"Failed to index the EHS manual into FAISS: {exc}", title="Indexing error")
    st.stop()

with st.sidebar:
    with st.container(border=True):
        st.markdown("**Knowledge base**")
        st.caption(f"Pages indexed: **{len(EHS_PAGES)}**")
        st.caption(f"FAISS chunks: **{len(indexed_chunks)}**")

chat_tab, doc_tab = st.tabs(
    [
        ":material/chat: Chat assistant",
        ":material/menu_book: Document explorer (3 pages)",
    ]
)

with chat_tab:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("sources"):
                render_grounding_sources(msg["sources"])

    prompt = st.chat_input(
        "Ask about EHS severity tiers, SLAs, offline capture, RCA, CAPA, or compliance...",
        key="ehs_chat_input",
        submit_mode="disable",
    )

    if not st.session_state.messages:
        suggestions_slot = st.empty()
        with suggestions_slot.container():
            st.caption("Try an example question (including an out-of-scope grounding check):")
            selected = st.pills(
                "Suggested questions",
                list(SUGGESTED_QUESTIONS.keys()),
                label_visibility="collapsed",
                key="suggested_question_pills",
            )
        if selected:
            prompt = SUGGESTED_QUESTIONS[selected]
        if prompt:
            suggestions_slot.empty()

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.status(":shimmer[Searching EHS manual...]", type="compact") as status:
                with st.status("Retrieving top FAISS excerpts", type="step"):
                    retrieved: list[RetrievedChunk] = retrieve_chunks(
                        vectorstore, prompt, k=top_k
                    )
                    st.write(
                        f"Matched {len(retrieved)} excerpts across pages "
                        + ", ".join(sorted({f"Page {c.page_number}" for c in retrieved}))
                    )
                status.update(
                    label=f"Retrieved {len(retrieved)} grounded excerpts",
                    state="complete",
                )

            try:
                answer = st.write_stream(
                    stream_grounded_answer(
                        question=prompt,
                        chunks=retrieved,
                        deepseek_api_key=deepseek_key,
                    )
                )
            except Exception as exc:
                answer = f"Error calling `{CHAT_MODEL}`: {exc}"
                st.error(answer, title="LLM request failed")

            serialized_sources = [
                {
                    "chunk_id": c.chunk_id,
                    "page_number": c.page_number,
                    "page_title": c.page_title,
                    "section": c.section,
                    "score": c.score,
                    "content": c.content,
                }
                for c in retrieved
            ]
            render_grounding_sources(serialized_sources)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": str(answer),
                "sources": serialized_sources,
            }
        )

with doc_tab:
    st.subheader(DOCUMENT_TITLE, anchor=False)

    filter_col, search_col = st.columns([1, 2], vertical_alignment="bottom")
    with filter_col:
        page_choice = st.segmented_control(
            "Filter by page",
            ["All", "Page 1", "Page 2", "Page 3"],
            default="All",
            key="doc_page_filter",
        )
    with search_col:
        keyword = st.text_input(
            "Search inside the 3-page manual",
            placeholder="e.g. 15 minutes, 30 years, PagerDuty, 5-Why, OSHA 300A...",
            type="search",
            key="doc_keyword_search",
        ).strip()

    visible_pages = [
        p
        for p in EHS_PAGES
        if (page_choice in (None, "All") or f"Page {p.page_number}" == page_choice)
        and (not keyword or keyword.lower() in p.content.lower() or keyword.lower() in p.title.lower())
    ]

    if not visible_pages:
        st.warning("No pages match that filter/search term.", icon=":material/search_off:")
    else:
        for page in visible_pages:
            with st.container(border=True):
                st.markdown(f"### Page {page.page_number}: {page.title}")
                st.caption(page.section)
                st.text(page.content)

    with st.expander(
        f"Inspect FAISS indexed chunks ({len(indexed_chunks)} chunks)",
        icon=":material/dataset:",
    ):
        chunk_rows = [
            {
                "Chunk ID": doc.metadata.get("chunk_id", ""),
                "Page": doc.metadata.get("page_number", 0),
                "Section": doc.metadata.get("section", ""),
                "Characters": len(doc.page_content),
                "Excerpt": doc.page_content,
            }
            for doc in indexed_chunks
        ]
        st.dataframe(
            pd.DataFrame(chunk_rows),
            hide_index=True,
            alt="Table of all FAISS-indexed document chunks and page metadata",
        )

import time
from datetime import date

import streamlit as st
from pypdf import PdfReader

from config import SOURCE_RELIABILITY
from core.llm import check_ollama
from core.pipeline import add_knowledge
from ui_kit import page_header, render, decision_row

PRESETS = {
    "(write your own)": None,
    "IT Documentation, January 2026":
        ("Server A is running Python 3.10.", "IT Documentation", "official_doc", date(2026, 1, 10)),
    "Infrastructure Update, December 2026":
        ("Server A was upgraded to Python 3.12.", "Infrastructure Update", "infra_update", date(2026, 12, 5)),
    "Legacy Wiki Page, December 2026":
        ("Server A is running Python 3.11.", "Legacy Wiki Page", "wiki", date(2026, 12, 8)),
}

st.session_state.setdefault("text", "")
st.session_state.setdefault("src_name", "IT Documentation")
st.session_state.setdefault("src_type", "official_doc")
st.session_state.setdefault("doc_date", date.today())


def apply_preset():
    preset = PRESETS[st.session_state["preset"]]
    if preset:
        (st.session_state["text"], st.session_state["src_name"],
         st.session_state["src_type"], st.session_state["doc_date"]) = preset


def read_upload(file):
    if file.name.lower().endswith(".pdf"):
        return "\n".join((p.extract_text() or "") for p in PdfReader(file).pages)
    return file.read().decode("utf-8", errors="ignore")


page_header("Add Memory",
            "Paste text or upload a document. Memora extracts the facts, then decides whether "
            "each one is new, an update, a duplicate, or a conflict.")

st.selectbox("Start from an example", list(PRESETS), key="preset", on_change=apply_preset)

left, right = st.columns([3, 2], gap="large")
with left:
    with st.container(border=True):
        st.text_area("What should Memora remember?", key="text", height=150,
                     placeholder="Server A is running Python 3.10.")
        uploaded = st.file_uploader("Or upload a document (.txt or .pdf)", type=["txt", "pdf"])
with right:
    with st.container(border=True):
        st.text_input("Source name", key="src_name")
        st.selectbox("Source type", list(SOURCE_RELIABILITY), key="src_type")
        st.date_input("Document date", key="doc_date")
        st.caption(f"Assumed reliability: {SOURCE_RELIABILITY[st.session_state['src_type']]:.2f}. "
                   f"This is a heuristic, not a measured value.")

if st.button("Process memory", type="primary"):
    text = st.session_state["text"].strip()
    source_name = st.session_state["src_name"].strip() or "Unnamed source"
    if uploaded is not None:
        text = read_upload(uploaded).strip()
        source_name = f"{source_name} ({uploaded.name})"

    if not text:
        st.warning("Enter some text or upload a document first.")
    else:
        ok, msg = check_ollama()
        if not ok:
            st.error(msg)
        else:
            start = time.time()
            with st.spinner("Extracting facts and checking for conflicts..."):
                results = add_knowledge(text, source_name, st.session_state["src_type"],
                                        st.session_state["doc_date"].isoformat())
            elapsed = time.time() - start

            if not results:
                st.warning("No facts could be extracted from this text. Try a clearer sentence.")
            else:
                rows = "".join(decision_row(r["decision"], r["fact"]["entity"],
                                            r["fact"]["attribute"], r["fact"]["value"],
                                            r["reasoning"]) for r in results)
                render(f'<div class="sec">What Memora decided</div><div>{rows}</div>')
                st.caption(f"{len(results)} fact(s) processed in {elapsed:.1f}s")
                if any(r["decision"] == "flag" for r in results):
                    st.warning("A conflict could not be resolved reliably, so it was flagged for review.")
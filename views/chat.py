import re

import streamlit as st

from core import database as db
from core.retrieval import ask
from ui_kit import page_header, render, esc, timeline

page_header("AI Memory Chat",
            "Ask in plain language. Answers come only from stored memories, with sources and confidence.")

st.session_state.setdefault("chat", [])


def submit(question):
    st.session_state["chat"].append({"role": "user", "content": question})
    st.session_state["chat"].append({"role": "assistant", "result": ask(question)})


def bold(text):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def render_result(result):
    if result["status"] == "not_found" or not result["groups"]:
        render(f'<div class="answer neutral"><div class="answer-head">{esc(result["answer_text"])}</div></div>')
        return
    for g in result["groups"]:
        css = "warn" if g["status"] == "unresolved" else ("neutral" if g["status"] == "not_found" else "")
        headline = g["headline"].replace("UNRESOLVED: ", "").rstrip(":")
        render(f'<div class="answer {css}"><div class="answer-head">{bold(esc(headline))}</div>'
               f'{timeline(g["evidence"])}</div>')


entities = db.get_entities()
if not entities:
    render('<div class="empty"><b>Memory is empty.</b><br>Add a memory first, then come back to ask questions.</div>')
    st.page_link("views/add_memory.py", label="Add a memory", icon=":material/add_circle:")
    st.stop()

for msg in st.session_state["chat"]:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            render_result(msg["result"])

if not st.session_state["chat"]:
    name = entities[0]["entity"]
    suggestions = [f"Which Python version does {name} currently use?",
                   f"What Python version did {name} use in January 2026?",
                   f"Show the history of {name}'s Python version"]
    st.caption("Try one of these")
    for i, q in enumerate(suggestions):
        if st.button(q, key=f"suggestion_{i}"):
            submit(q)
            st.rerun()

question = st.chat_input("Ask about what Memora remembers...")
if question:
    submit(question)
    st.rerun()

if st.session_state["chat"] and st.button("Clear conversation"):
    st.session_state["chat"] = []
    st.rerun()
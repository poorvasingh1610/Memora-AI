import pandas as pd
import streamlit as st

from core import database as db
from core import resolution
from ui_kit import page_header, render, esc, claim_card, DECISION_UI

page_header("Conflict Centre",
            "When sources disagree and the evidence can't settle it, Memora asks you. "
            "Compare the claims, then decide.")

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def why_flagged(mems):
    ids = {m["id"] for m in mems}
    for c in db.get_conflicts():                     # newest first
        if c["decision"] == "flag" and c["new_memory_id"] in ids:
            return c["reasoning"]
    return ""


tab_review, tab_log = st.tabs(["Needs review", "Decision log"])

with tab_review:
    groups = {}
    for m in db.get_memories(status="conflicted"):
        groups.setdefault((m["entity"], m["attribute"]), []).append(m)

    if not groups:
        render('<div class="empty"><b>No open conflicts.</b><br>Add a contradicting memory '
               'from a weaker source and it will appear here.</div>')

    for (entity, attr), mems in groups.items():
        pretty = attr.replace("_", " ")
        render(f'<div class="sec">{esc(entity)} {esc(pretty)}</div>')
        reason = why_flagged(mems)
        if reason:
            st.caption(f"Why flagged: {reason}")
        for col, m in zip(st.columns(len(mems), gap="medium"), mems):
            with col:
                render(claim_card(m))
                if st.button("This is correct", key=f"keep_{m['id']}", type="primary"):
                    resolution.keep(m["id"])
                    st.session_state["flash"] = f"{entity} {pretty}: {m['value']} is now the current value."
                    st.rerun()
                if st.button("This is wrong", key=f"reject_{m['id']}"):
                    resolution.reject(m["id"])
                    st.session_state["flash"] = f"{m['value']} was rejected for {entity} {pretty}."
                    st.rerun()

with tab_log:
    rows = []
    for c in db.get_conflicts():
        new = db.get_memory(c["new_memory_id"]) if c["new_memory_id"] else None
        old = db.get_memory(c["existing_memory_id"]) if c["existing_memory_id"] else None
        base = new or old
        if not base:
            continue
        resolved = "Yes" if c["resolved"] else ("No" if c["decision"] == "flag" else "")
        rows.append({
            "When": c["created_at"].replace("T", " "),
            "Decision": DECISION_UI.get(c["decision"], ("", c["decision"]))[1],
            "Entity": base["entity"],
            "Attribute": base["attribute"].replace("_", " "),
            "Existing value": old["value"] if old else "",
            "New value": new["value"] if new else "",
            "Existing source": old["source_name"] if old else "",
            "New source": new["source_name"] if new else "",
            "Existing conf.": old["confidence"] if old else None,
            "New conf.": new["confidence"] if new else None,
            "Reasoning": c["reasoning"],
            "Resolved": resolved,
        })

    if not rows:
        render('<div class="empty">No decisions yet.</div>')
    else:
        df = pd.DataFrame(rows)
        chosen = st.multiselect("Show decisions", sorted(df["Decision"].unique()),
                                default=sorted(df["Decision"].unique()))
        st.dataframe(df[df["Decision"].isin(chosen)], hide_index=True)
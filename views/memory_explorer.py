import pandas as pd
import streamlit as st

from core import database as db
from ui_kit import (page_header, render, esc, fmt_date, chip, confidence,
                    kv_rows, STATUS_LABEL, DECISION_UI)

page_header("Memory Explorer", "Search every stored fact, filter it, and trace where it came from.")

LABELS = {**STATUS_LABEL, "duplicate": "Corroboration"}

records = db.get_memories()
if not records:
    render('<div class="empty"><b>Nothing stored yet.</b><br>Add a memory first.</div>')
    st.page_link("views/add_memory.py", label="Add a memory", icon=":material/add_circle:")
    st.stop()

df = pd.DataFrame(records)
df["status_label"] = df["status"].map(LABELS).fillna(df["status"])

c1, c2, c3, c4 = st.columns([2, 1, 1, 1])
query = c1.text_input("Search", placeholder="Value, entity, source, evidence...")
entities = c2.multiselect("Entity", sorted(df["entity"].unique()))
attrs = c3.multiselect("Attribute", sorted(df["attribute"].unique()))
sources = c4.multiselect("Source", sorted(df["source_name"].unique()))
statuses = st.multiselect("Validity", ["Current", "Historical", "Unresolved", "Rejected", "Corroboration"],
                          default=["Current", "Historical", "Unresolved"])

view = df[df["status_label"].isin(statuses)]
if entities:
    view = view[view["entity"].isin(entities)]
if attrs:
    view = view[view["attribute"].isin(attrs)]
if sources:
    view = view[view["source_name"].isin(sources)]
if query:
    haystack = (view["entity"] + " " + view["attribute"] + " " + view["value"] + " "
                + view["source_name"] + " " + view["evidence"].fillna("")).str.lower()
    view = view[haystack.str.contains(query.lower(), regex=False)]

view = view.sort_values(["entity", "attribute", "valid_from"])
table = view[["id", "entity", "attribute", "value", "status_label", "valid_from", "valid_to",
              "confidence", "source_name", "source_type"]].rename(columns={
    "id": "ID", "entity": "Entity", "attribute": "Attribute", "value": "Value",
    "status_label": "Status", "valid_from": "Valid from", "valid_to": "Valid to",
    "confidence": "Confidence", "source_name": "Source", "source_type": "Source type"})
st.dataframe(table, hide_index=True)
st.caption(f"{len(view)} of {len(df)} records")

if view.empty:
    st.stop()

render('<div class="sec">Trace a memory</div>')
options = {f"#{r.id}  {r.entity} {r.attribute.replace('_', ' ')} = {r.value}  ({r.status_label})": r.id
           for r in view.itertuples()}
mid = options[st.selectbox("Choose a record", list(options))]

m = db.get_memory(mid)
src = db.get_source(m["source_id"])

if m["valid_from"] and m["valid_to"]:
    valid = f"{fmt_date(m['valid_from'])} to {fmt_date(m['valid_to'])}"
elif m["valid_from"]:
    valid = f"Since {fmt_date(m['valid_from'])}"
else:
    valid = "Start date unknown"

chip_kind = "dup" if m["status"] == "duplicate" else m["status"]
render(kv_rows([
    ("Entity", esc(m["entity"])),
    ("Attribute", esc(m["attribute"].replace("_", " "))),
    ("Value", f"<b>{esc(m['value'])}</b>"),
    ("Status", chip(chip_kind, LABELS.get(m["status"], m["status"]))),
    ("Valid", esc(valid)),
    ("Confidence", confidence(m["confidence"])),
    ("Source", esc(f"{m['source_name']} ({m['source_type']})")),
    ("Source reliability", esc(f"{m['reliability']:.2f} (heuristic score for this source type)")),
    ("Document date", esc(fmt_date(src["doc_date"]) or "Not provided")),
    ("Extracted at", esc(m["created_at"].replace("T", " "))),
    ("Evidence sentence", esc(m["evidence"] or "Not recorded")),
]))

with st.expander("Source document text"):
    st.text((src["raw_text"] or "(not stored)")[:1500])

corroborations = db.get_corroborations(mid)
render('<div class="sec">Other sources reporting the same fact</div>')
if corroborations:
    for c in corroborations:
        st.markdown(f"- **{c['source_name']}** ({c['source_type']}), {fmt_date(c['valid_from'])}")
else:
    st.caption("None. This fact comes from a single source.")

render('<div class="sec">Decision trail</div>')
trail = ""
for c in db.get_conflicts_for(mid):
    kind, label = DECISION_UI.get(c["decision"], ("dup", c["decision"]))
    trail += (f'<div class="res"><div class="res-chip">{chip(kind, label)}</div><div class="res-main">'
              f'<div>{esc(c["reasoning"])}</div>'
              f'<div class="res-why">{esc(c["created_at"].replace("T", " "))}</div></div></div>')
render(f"<div>{trail}</div>" if trail else '<div class="empty">No decisions recorded.</div>')
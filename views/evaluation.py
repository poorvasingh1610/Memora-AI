
import streamlit as st
import pandas as pd
import plotly.express as px

from core import database as db
import ui_kit as ui


ui.inject_css()
ui.page_header(
    "Evaluation Dashboard",
    "Inspect memory quality, provenance, temporal coverage and confidence."
)

memories = db.get_memories()

if not memories:
    st.info("No memory records available. Add information before evaluating the system.")
    st.stop()


def read_field(row, *keys, default=None):
    for key in keys:
        try:
            value = row[key]
            if value is not None:
                return value
        except (KeyError, IndexError, TypeError):
            continue
    return default


# Convert database rows into a consistent format.
records = []

for row in memories:
    records.append({
        "ID": read_field(row, "id"),
        "Entity": read_field(row, "entity", "entity_name", "entity_key", default="Unknown"),
        "Attribute": read_field(row, "attribute", "attribute_name", "attr_key", default="Unknown"),
        "Value": read_field(row, "value", default=""),
        "Status": str(read_field(row, "status", default="unknown")).lower(),
        "Confidence": float(read_field(row, "confidence", default=0) or 0),
        "Source": read_field(row, "source_name", "source", default=""),
        "Evidence": read_field(row, "evidence", default=""),
        "Valid from": read_field(row, "valid_from"),
        "Valid to": read_field(row, "valid_to"),
    })

df = pd.DataFrame(records)

total = len(df)
current = int((df["Status"] == "current").sum())
historical = int((df["Status"] == "historical").sum())
conflicted = int((df["Status"] == "conflicted").sum())

source_coverage = (
    df["Source"].fillna("").astype(str).str.strip().ne("").mean() * 100
)
evidence_coverage = (
    df["Evidence"].fillna("").astype(str).str.strip().ne("").mean() * 100
)
date_coverage = df["Valid from"].notna().mean() * 100
average_score = df["Confidence"].mean()

# Main metrics
st.markdown("### Memory database overview")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total records", total)
c2.metric("Current facts", current)
c3.metric("Historical facts", historical)
c4.metric("Unresolved facts", conflicted)

st.divider()

# Quality and provenance coverage
st.markdown("### Data quality and provenance")

q1, q2, q3 = st.columns(3)
q1.metric("Source coverage", f"{source_coverage:.1f}%")
q2.metric("Evidence coverage", f"{evidence_coverage:.1f}%")
q3.metric("Temporal date coverage", f"{date_coverage:.1f}%")

st.caption(
    "Coverage measures the percentage of stored records containing "
    "the corresponding information. It does not measure factual correctness."
)

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.markdown("### Memory status distribution")

    status_counts = (
        df["Status"].value_counts()
        .rename_axis("Status")
        .reset_index(name="Records")
    )

    fig_status = px.pie(
        status_counts,
        names="Status",
        values="Records",
        hole=0.55,
    )
    fig_status.update_layout(
        height=330,
        margin=dict(t=20, b=20, l=10, r=10),
        legend_title_text="Status",
    )
    st.plotly_chart(fig_status, use_container_width=True)

with right:
    st.markdown("### Confidence score distribution")

    fig_confidence = px.histogram(
        df,
        x="Confidence",
        nbins=10,
        labels={"Confidence": "Heuristic score"},
    )
    fig_confidence.update_layout(
        height=330,
        margin=dict(t=20, b=20, l=10, r=10),
        yaxis_title="Number of records",
    )
    st.plotly_chart(fig_confidence, use_container_width=True)

st.metric(
    "Average heuristic confidence score",
    f"{average_score:.2f}",
)

st.caption(
    "This is a rule-based heuristic score, not a calibrated probability "
    "or independently measured accuracy."
)

st.divider()

# Source distribution
st.markdown("### Source contribution")

source_counts = (
    df["Source"]
    .fillna("Not recorded")
    .replace("", "Not recorded")
    .value_counts()
    .rename_axis("Source")
    .reset_index(name="Records")
)

st.dataframe(source_counts, use_container_width=True, hide_index=True)

st.divider()

# Full record inspection
st.markdown("### Evaluation record table")

status_filter = st.multiselect(
    "Filter by memory status",
    options=sorted(df["Status"].unique()),
    default=sorted(df["Status"].unique()),
)

filtered = df[df["Status"].isin(status_filter)]

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True,
)

st.caption(
    f"Showing {len(filtered)} of {total} stored memory records."
)

# Export actual records
csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download evaluation records (CSV)",
    data=csv_data,
    file_name="memora_evaluation_records.csv",
    mime="text/csv",
)

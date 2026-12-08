import streamlit as st
import networkx as nx
import plotly.graph_objects as go

from core import database as db
import ui_kit as ui


def get_value(row, *possible_keys, default=""):
    """Read a field even if the database uses a slightly different column name."""
    for key in possible_keys:
        try:
            value = row[key]
            if value is not None:
                return value
        except (KeyError, IndexError, TypeError):
            pass
    return default


ui.inject_css()
ui.page_header(
    "Memory Graph",
    "Explore how entities, attributes and stored facts are connected."
)

memories = db.get_memories()

if not memories:
    st.info("No memories are stored yet. Add some information to build your graph.")
    st.stop()


# Build a graph from the actual database records.
graph = nx.Graph()

node_details = {}
status_colours = {
    "current": "#16A085",
    "historical": "#94A3B8",
    "conflicted": "#E59B28",
    "rejected": "#D9534F",
}

for index, memory in enumerate(memories):
    memory_id = get_value(memory, "id", default=index)
    entity = str(get_value(memory, "entity", "entity_name", "entity_key", default="Unknown entity"))
    attribute = str(get_value(memory, "attribute", "attr_key", "attribute_name", default="Unknown attribute"))
    value = str(get_value(memory, "value", default="Unknown value"))
    status = str(get_value(memory, "status", default="current")).lower()
    source = str(get_value(memory, "source_name", "source", default="Unknown source"))

    entity_id = f"entity::{entity.lower()}"
    attribute_id = f"attribute::{entity.lower()}::{attribute.lower()}"
    fact_id = f"fact::{memory_id}"

    # Add the three levels: entity, attribute and fact.
    graph.add_node(entity_id, label=entity, kind="entity")
    graph.add_node(attribute_id, label=attribute.replace("_", " "), kind="attribute")
    graph.add_node(fact_id, label=value, kind="fact", status=status)

    graph.add_edge(entity_id, attribute_id)
    graph.add_edge(attribute_id, fact_id)

    node_details[entity_id] = {
        "label": entity,
        "kind": "Entity",
        "status": "—",
        "source": "—",
    }
    node_details[attribute_id] = {
        "label": attribute.replace("_", " "),
        "kind": "Attribute",
        "status": "—",
        "source": "—",
    }
    node_details[fact_id] = {
        "label": value,
        "kind": "Stored fact",
        "status": status.title(),
        "source": source,
    }


if graph.number_of_nodes() == 0:
    st.info("There are no graph nodes to display.")
    st.stop()


# Calculate positions for the graph.
positions = nx.spring_layout(graph, seed=42, k=1.1)

# Draw connecting lines.
edge_x = []
edge_y = []

for source_node, target_node in graph.edges():
    x0, y0 = positions[source_node]
    x1, y1 = positions[target_node]

    edge_x.extend([x0, x1, None])
    edge_y.extend([y0, y1, None])

edge_trace = go.Scatter(
    x=edge_x,
    y=edge_y,
    mode="lines",
    line=dict(width=1.5, color="#CBD5E1"),
    hoverinfo="none",
)


# Draw nodes, grouped by type/status.
node_x = []
node_y = []
node_text = []
node_colours = []
node_sizes = []

for node_id in graph.nodes():
    x, y = positions[node_id]
    details = node_details[node_id]

    node_x.append(x)
    node_y.append(y)

    node_text.append(
        f"<b>{details['label']}</b>"
        f"<br>Type: {details['kind']}"
        f"<br>Status: {details['status']}"
        f"<br>Source: {details['source']}"
    )

    if details["kind"] == "Entity":
        node_colours.append("#3156D8")
        node_sizes.append(30)
    elif details["kind"] == "Attribute":
        node_colours.append("#8B78D6")
        node_sizes.append(23)
    else:
        node_colours.append(
            status_colours.get(details["status"].lower(), "#64748B")
        )
        node_sizes.append(20)


node_trace = go.Scatter(
    x=node_x,
    y=node_y,
    mode="markers+text",
    text=[node_details[node]["label"] for node in graph.nodes()],
    textposition="bottom center",
    textfont=dict(size=11, color="#263449"),
    hovertext=node_text,
    hoverinfo="text",
    marker=dict(
        size=node_sizes,
        color=node_colours,
        line=dict(width=1.5, color="#FFFFFF"),
    ),
)

fig = go.Figure(data=[edge_trace, node_trace])

fig.update_layout(
    height=620,
    margin=dict(l=20, r=20, t=25, b=20),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    showlegend=False,
    xaxis=dict(visible=False),
    yaxis=dict(visible=False),
    hoverlabel=dict(bgcolor="white", font_size=13),
)

st.plotly_chart(fig, use_container_width=True)

st.markdown("### Graph legend")

legend_cols = st.columns(5)
legend_items = [
    ("#3156D8", "Entity"),
    ("#8B78D6", "Attribute"),
    ("#16A085", "Current fact"),
    ("#94A3B8", "Historical fact"),
    ("#E59B28", "Unresolved conflict"),
]

for column, (colour, label) in zip(legend_cols, legend_items):
    column.markdown(
        f"<span style='color:{colour};font-size:20px'>●</span> {label}",
        unsafe_allow_html=True,
    )

st.caption(
    "Each connection is built from a stored memory record. "
    "Select a node or hover over it to inspect its details."
)

st.markdown("### Graph summary")

col1, col2, col3 = st.columns(3)
col1.metric("Entities", sum(1 for n in graph.nodes if n.startswith("entity::")))
col2.metric("Attributes", sum(1 for n in graph.nodes if n.startswith("attribute::")))
col3.metric("Memory facts", sum(1 for n in graph.nodes if n.startswith("fact::")))
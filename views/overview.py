
import streamlit as st

from core import database as db
from core.demo import load_demo

from ui_kit import (
    page_header,
    render,
    stat_strip,
    bars,
    decision_row,
    timeline,
    to_version,
    esc
)


# =========================================================
# PAGE HEADER
# =========================================================

page_header(
    "Memory Intelligence",
    "A unified view of what your AI remembers, "
    "what has changed, and what needs attention."
)


# =========================================================
# DATABASE STATISTICS
# =========================================================

stats = db.get_stats()

by_status = stats["by_status"]
by_decision = stats["by_decision"]

total = stats["total"]

current = by_status.get("current", 0)
historical = by_status.get("historical", 0)
conflicted = by_status.get("conflicted", 0)
rejected = by_status.get("rejected", 0)

avg_conf = stats["avg_confidence"]


# =========================================================
# EMPTY DATABASE STATE
# =========================================================

if total == 0:

    render(
        """
        <div class="empty">
            <h3 style="color:#17243A;margin-top:0;">
                Welcome to Memora AI
            </h3>
            <p>
                Your intelligent memory workspace is ready.
                Start by adding information or load the
                demonstration scenario to explore how Memora works.
            </p>
        </div>
        """
    )

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown("### Start building memory")
        st.write(
            "Add a document or enter information that "
            "Memora can extract and remember."
        )

        st.page_link(
            "views/add_memory.py",
            label="Add your first memory",
            icon=":material/add_circle:"
        )

    with right:
        st.markdown("### Explore a demonstration")
        st.write(
            "Load a sample IT infrastructure scenario "
            "with updates, duplicates and conflicting information."
        )

        if st.button(
            "Load demonstration data",
            type="primary",
            use_container_width=True
        ):
            load_demo()
            st.rerun()

    st.stop()


# =========================================================
# KPI CARDS
# =========================================================

render(
    stat_strip([
        (total, "Total memory records", ""),
        (current, "Current facts", ""),
        (historical, "Historical facts", ""),
        (conflicted, "Needs human review",
         "warn" if conflicted else "")
    ])
)


# =========================================================
# SECONDARY INFORMATION
# =========================================================

left, right = st.columns([1.6, 1], gap="large")

with left:

    render('<div class="sec">Memory activity</div>')

    groups = {}

    for m in db.get_memories(status="conflicted"):

        groups.setdefault(
            (m["entity"], m["attribute"]),
            []
        ).append(m)

    if groups:

        for (entity, attr), memories in groups.items():

            title = (
                f"{esc(entity)} · "
                f"{esc(attr.replace('_', ' '))}"
            )

            render(
                f'<div class="attn">'
                f'<div class="attn-title">{title}</div>'
                f'<div class="tl-when">'
                f'{len(memories)} competing claims require review'
                f'</div>'
                '</div>'
            )

            render(
                timeline([
                    to_version(m)
                    for m in sorted(
                        memories,
                        key=lambda x: x["valid_from"] or ""
                    )
                ])
            )

        st.page_link(
            "views/conflict_centre.py",
            label="Review unresolved conflicts",
            icon=":material/compare_arrows:"
        )

    else:

        render(
            """
            <div class="empty">
                <b style="color:#159B70;">
                    No unresolved conflicts
                </b>
                <p style="margin-bottom:0;">
                    All currently stored claims have a
                    non-conflicted status.
                </p>
            </div>
            """
        )


with right:

    render('<div class="sec">Decision intelligence</div>')

    render(
        f"""
        <div class="stat">
            <div class="stat-l">AVERAGE HEURISTIC CONFIDENCE</div>
            <div class="stat-n">{avg_conf:.2f}</div>
            <div class="stat-l">
                Based on stored memory confidence scores.
                Not a calibrated probability.
            </div>
        </div>
        """
    )

    st.write("")

    render('<div class="sec">Decision breakdown</div>')

    render(bars(by_decision))


# =========================================================
# RECENT ACTIVITY
# =========================================================

render('<div class="sec">Recent memory decisions</div>')

recent = db.get_conflicts()[:7]

if not recent:

    render(
        '<div class="empty">No memory decisions recorded yet.</div>'
    )

else:

    for conflict in recent:

        memory_id = conflict["new_memory_id"]

        memory = (
            db.get_memory(memory_id)
            if memory_id else None
        )

        if memory:

            render(
                decision_row(
                    conflict["decision"],
                    memory["entity"],
                    memory["attribute"],
                    memory["value"],
                    conflict["reasoning"]
                )
            )


# =========================================================
# QUICK ACTIONS
# =========================================================

render('<div class="sec">Workspace shortcuts</div>')

c1, c2, c3 = st.columns(3)

with c1:
    st.page_link(
        "views/add_memory.py",
        label="Add new information",
        icon=":material/add_circle:",
        use_container_width=True
    )

with c2:
    st.page_link(
        "views/memory_explorer.py",
        label="Explore memories",
        icon=":material/database:",
        use_container_width=True
    )

with c3:
    st.page_link(
        "views/chat.py",
        label="Ask Memora AI",
        icon=":material/forum:",
        use_container_width=True
    )


# =========================================================
# DATA MANAGEMENT
# =========================================================

with st.expander("Data management"):

    st.warning(
        "Resetting the demonstration database will delete "
        "all currently stored memories and conflict records."
    )

    if "confirm_reset" not in st.session_state:
        st.session_state["confirm_reset"] = False

    sure = st.checkbox(
        "I understand that this action deletes my stored data.",
        key="confirm_reset"
    )

    if st.button(
        "Reset and load demonstration",
        disabled=not sure
    ):
        load_demo()
        st.rerun()

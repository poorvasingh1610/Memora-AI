
import streamlit as st

from core.database import init_db
from ui_kit import inject_css

st.set_page_config(
    page_title="Memora AI | Intelligent Memory",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialise persistent storage
init_db()

# Apply global design system
inject_css()

# Sidebar branding
with st.sidebar:
    st.markdown(
        """
        <div class="brand-container">
            <div class="brand-icon">M</div>
            <div>
                <div class="brand-name">MEMORA</div>
                <div class="brand-subtitle">INTELLIGENT MEMORY</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown('<div class="sidebar-divider"></div>',
                unsafe_allow_html=True)

    st.markdown(
        '<div class="sidebar-section">WORKSPACE</div>',
        unsafe_allow_html=True
    )

# Navigation
pages = {
    "WORKSPACE": [
        st.Page(
            "views/overview.py",
            title="Overview",
            icon=":material/dashboard:",
            default=True
        ),
        st.Page(
            "views/add_memory.py",
            title="Add Memory",
            icon=":material/add_circle:"
        ),
        st.Page(
            "views/memory_explorer.py",
            title="Memory Explorer",
            icon=":material/database:"
        ),
    ],
    "INTELLIGENCE": [
        st.Page(
            "views/chat.py",
            title="AI Memory Chat",
            icon=":material/psychology:"
        ),
        st.Page(
            "views/conflict_centre.py",
            title="Conflict Centre",
            icon=":material/compare_arrows:"
        ),
        st.Page(
            "views/memory_graph.py", 
            title="Memory Graph",
            icon=":material/hub:"),
            st.Page(
                "views/evaluation.py", 
                title="Evaluation", 
                icon=":material/analytics:"),
    ]
}

navigation = st.navigation(pages)

with st.sidebar:
    st.markdown('<div class="sidebar-bottom">',
                unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sidebar-status">
            <span class="status-dot"></span>
            Memory engine active
        </div>
        <div class="sidebar-footer">
            MEMORA AI · PROTOTYPE
        </div>
        """,
        unsafe_allow_html=True
    )

navigation.run()

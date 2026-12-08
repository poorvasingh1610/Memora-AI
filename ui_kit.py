
import html
from datetime import datetime

import streamlit as st
from core import database as db


# =========================================================
# MEMORA AI — DESIGN SYSTEM
# =========================================================

CSS = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --ink: #17243A;
    --muted: #718096;
    --brand: #4563EB;
    --brand-light: #EEF1FF;
    --surface: #FFFFFF;
    --background: #F5F7FB;
    --line: #E7EAF1;
    --success: #159B70;
    --success-bg: #E9F7F1;
    --warning: #D58A24;
    --warning-bg: #FFF5E6;
    --danger: #D94C55;
    --danger-bg: #FFF0F0;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--background);
    color: var(--ink);
}

.block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

[data-testid="stSidebar"] {
    background: #101B2D;
    border-right: 1px solid #24324A;
}

[data-testid="stSidebar"] > div:first-child {
    background: #101B2D;
}

[data-testid="stSidebar"] * {
    color: #E7ECF5;
}

[data-testid="stSidebarNav"] {
    padding-top: 0.5rem;
}

[data-testid="stSidebarNav"] li {
    margin-bottom: 5px;
}

[data-testid="stSidebarNav"] a {
    border-radius: 9px;
    padding: 10px 12px;
}

[data-testid="stSidebarNav"] a:hover {
    background: #1D2C45;
}

[data-testid="stSidebarNav"] a[aria-current="page"] {
    background: #263D67;
    color: #FFFFFF;
}

.brand-container {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px 5px 20px;
}

.brand-icon {
    height: 43px;
    width: 43px;
    border-radius: 12px;
    background: linear-gradient(135deg,#6681FF,#3453D9);
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 23px;
    font-weight: 800;
    color: white;
}

.brand-name {
    color: white;
    font-size: 19px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.brand-subtitle {
    color: #9DABC3;
    font-size: 9px;
    letter-spacing: 1.5px;
    margin-top: 2px;
}

.sidebar-divider {
    height: 1px;
    background: #293750;
    margin-bottom: 18px;
}

.sidebar-section {
    color: #8190AA;
    font-size: 10px;
    letter-spacing: 1.5px;
    font-weight: 700;
    margin: 12px 0 8px;
}

.sidebar-bottom {
    margin-top: 35px;
    padding-top: 15px;
    border-top: 1px solid #293750;
}

.sidebar-status {
    font-size: 11px;
    color: #A8B6CC;
}

.status-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #35CA91;
    margin-right: 7px;
}

.sidebar-footer {
    font-size: 9px;
    color: #72829D;
    letter-spacing: 1px;
    margin-top: 12px;
}

.pg-title {
    font-size: 31px;
    font-weight: 800;
    letter-spacing: -1.1px;
    color: var(--ink);
    margin: 0;
}

.pg-sub {
    font-size: 14px;
    color: var(--muted);
    margin: 5px 0 25px;
    line-height: 1.6;
}

.sec {
    font-size: 16px;
    font-weight: 700;
    color: var(--ink);
    margin: 25px 0 12px;
}

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 39px;
    transition: all 0.2s ease;
}

.stButton > button[kind="primary"] {
    background: var(--brand);
    border: 1px solid var(--brand);
    color: white;
}

.stButton > button[kind="primary"]:hover {
    background: #344FD0;
    border-color: #344FD0;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 9px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid var(--line);
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: var(--muted);
    font-size: 12px;
}

[data-testid="stMetricValue"] {
    color: var(--ink);
    font-weight: 800;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 20px;
    border-bottom: 1px solid var(--line);
}

.stTabs [data-baseweb="tab"] {
    font-weight: 600;
}

.stExpander {
    border: 1px solid var(--line);
    border-radius: 10px;
}

.stDataFrame {
    border: 1px solid var(--line);
    border-radius: 10px;
}

.stChatMessage {
    border-radius: 12px;
}

.stAlert {
    border-radius: 10px;
}

.stats {
    display: grid;
    grid-template-columns: repeat(4,minmax(0,1fr));
    gap: 14px;
    margin: 12px 0 25px;
}

.stat {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 20px;
    min-width: 0;
}

.stat-n {
    font-size: 30px;
    font-weight: 800;
    color: var(--ink);
    letter-spacing: -1px;
}

.stat-l {
    font-size: 12px;
    color: var(--muted);
    margin-top: 5px;
}

.stat.warn {
    border-left: 4px solid var(--warning);
}

.stat.warn .stat-n {
    color: var(--warning);
}

.chip {
    display: inline-block;
    padding: 4px 9px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 700;
}

.chip.current, .chip.update {
    background: var(--success-bg);
    color: var(--success);
}

.chip.historical, .chip.dup, .chip.history {
    background: #EEF1F6;
    color: #68778C;
}

.chip.conflicted, .chip.flag {
    background: var(--warning-bg);
    color: var(--warning);
}

.chip.rejected, .chip.reject {
    background: var(--danger-bg);
    color: var(--danger);
}

.chip.new {
    background: var(--brand-light);
    color: var(--brand);
}

.tl {
    position: relative;
    margin: 12px 0 5px 5px;
    padding-left: 20px;
    border-left: 2px solid var(--line);
}

.tl-item {
    position: relative;
    padding-bottom: 20px;
}

.tl-dot {
    position: absolute;
    left: -27px;
    top: 5px;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #94A3B8;
    border: 2px solid white;
}

.tl-item.current .tl-dot {
    background: var(--success);
}

.tl-item.conflicted .tl-dot {
    background: var(--warning);
}

.tl-item.rejected .tl-dot {
    background: var(--danger);
}

.tl-value {
    font-size: 15px;
    font-weight: 700;
    margin-right: 8px;
}

.tl-when, .tl-src, .tl-ev {
    font-size: 12px;
    color: var(--muted);
    margin-top: 4px;
}

.tl-ev {
    font-style: italic;
}

.conf {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11px;
    color: var(--muted);
    margin-top: 7px;
}

.conf-track {
    width: 85px;
    height: 6px;
    background: var(--line);
    border-radius: 5px;
    overflow: hidden;
}

.conf-fill {
    height: 100%;
}

.answer {
    background: white;
    border: 1px solid var(--line);
    border-left: 4px solid var(--success);
    border-radius: 11px;
    padding: 17px;
    margin-bottom: 13px;
}

.answer.warn {
    border-left-color: var(--warning);
}

.answer.neutral {
    border-left-color: #94A3B8;
}

.answer-head {
    font-size: 15px;
    font-weight: 600;
    line-height: 1.6;
}

.attn {
    background: white;
    border: 1px solid var(--line);
    border-left: 4px solid var(--warning);
    border-radius: 11px;
    padding: 15px;
    margin-bottom: 12px;
}

.attn-title {
    font-weight: 700;
}

.res {
    display: flex;
    gap: 12px;
    align-items: flex-start;
    padding: 13px 0;
    border-bottom: 1px solid var(--line);
}

.res-chip {
    min-width: 145px;
}

.res-main {
    flex: 1;
}

.res-why {
    font-size: 12px;
    color: var(--muted);
    margin-top: 4px;
}

.empty {
    background: white;
    border: 1px dashed #CAD2DF;
    border-radius: 12px;
    padding: 25px;
    color: var(--muted);
}

.claim {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 17px;
}

.claim-value {
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 5px;
}

.kv {
    display: flex;
    gap: 15px;
    padding: 10px 0;
    border-bottom: 1px solid var(--line);
    font-size: 13px;
}

.kv-k {
    width: 150px;
    flex-shrink: 0;
    color: var(--muted);
}

.kv-v {
    flex: 1;
    word-break: break-word;
}

.bar-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 13px 0;
    font-size: 12px;
}

.bar-label {
    width: 150px;
}

.bar-track {
    flex: 1;
    height: 9px;
    background: #EEF1F6;
    border-radius: 10px;
    overflow: hidden;
}

.bar-fill {
    height: 100%;
    background: var(--brand);
}

.bar-fill.flag {
    background: var(--warning);
}

.bar-fill.reject {
    background: var(--danger);
}

.bar-n {
    width: 25px;
    text-align: right;
}

@media(max-width:800px) {
    .stats {
        grid-template-columns: repeat(2,minmax(0,1fr));
    }
}
"""


# =========================================================
# CORE UI FUNCTIONS
# =========================================================

def inject_css():
    st.markdown(
        f"<style>{CSS}</style>",
        unsafe_allow_html=True
    )


def render(markup):
    st.markdown(markup, unsafe_allow_html=True)


def esc(value):
    return html.escape("" if value is None else str(value))


def fmt_date(value):
    if not value:
        return ""
    try:
        return datetime.strptime(
            value[:10], "%Y-%m-%d"
        ).strftime("%d %b %Y").lstrip("0")
    except ValueError:
        return value


def page_header(title, subtitle):
    render(
        f'<div class="pg-title">{esc(title)}</div>'
        f'<div class="pg-sub">{esc(subtitle)}</div>'
    )


def chip(kind, text):
    return (
        f'<span class="chip {esc(kind)}">'
        f'{esc(text)}</span>'
    )


def confidence(value):
    c = max(0.0, min(1.0, float(value or 0)))
    color = (
        "var(--success)" if c >= 0.75
        else "var(--warning)" if c >= 0.5
        else "var(--danger)"
    )

    return (
        '<div class="conf">'
        '<div class="conf-track">'
        f'<div class="conf-fill" style="width:{c*100:.0f}%;background:{color}"></div>'
        '</div>'
        f'<span>Heuristic score: {c:.2f}</span>'
        '</div>'
    )


STATUS_LABEL = {
    "current": "Current",
    "historical": "Historical",
    "conflicted": "Unresolved",
    "rejected": "Rejected"
}


DECISION_UI = {
    "insert": ("new", "New fact"),
    "duplicate": ("dup", "Duplicate merged"),
    "replace": ("update", "Replaced old value"),
    "modify": ("update", "Refined value"),
    "coexist": ("history", "Kept as history"),
    "reject": ("reject", "Rejected"),
    "flag": ("flag", "Needs review"),
    "manual_keep": ("update", "You kept this"),
    "manual_reject": ("reject", "You rejected this")
}


BAR_ORDER = [
    ("insert", "New facts"),
    ("replace", "Replaced"),
    ("modify", "Refined"),
    ("duplicate", "Duplicates merged"),
    ("coexist", "Kept as history"),
    ("flag", "Flagged for review"),
    ("reject", "Rejected"),
    ("manual_keep", "Kept by you"),
    ("manual_reject", "Rejected by you")
]


def to_version(m):
    return {
        "value": m["value"],
        "status": m["status"],
        "valid_from": m["valid_from"],
        "valid_to": m["valid_to"],
        "confidence": m["confidence"],
        "source": m["source_name"],
        "source_type": m["source_type"],
        "evidence": m["evidence"],
        "corroborations": db.count_corroborations(m["id"])
    }


def timeline(versions):
    items = []

    for v in reversed(versions):
        status = v["status"]
        start = fmt_date(v.get("valid_from"))
        end = fmt_date(v.get("valid_to"))

        if end:
            when = f"{start or 'Start unknown'} – {end}"
        elif start:
            when = f"Since {start}"
        else:
            when = "Start date unknown"

        n = v.get("corroborations") or 0
        also = (
            f'<div class="tl-src">Also reported by {n} other source(s)</div>'
            if n else ""
        )

        quote = (
            f'<div class="tl-ev">“{esc(v["evidence"])}”</div>'
            if v.get("evidence") else ""
        )

        items.append(
            f'<div class="tl-item {esc(status)}">'
            '<div class="tl-dot"></div>'
            '<div>'
            f'<span class="tl-value">{esc(v["value"])}</span>'
            f'{chip(status, STATUS_LABEL.get(status, status))}'
            '</div>'
            f'<div class="tl-when">{esc(when)}</div>'
            f'<div class="tl-src">Source: {esc(v["source"])} '
            f'({esc(v["source_type"])})</div>'
            f'{also}{quote}{confidence(v["confidence"])}'
            '</div>'
        )

    return '<div class="tl">' + "".join(items) + '</div>'


def stat_strip(items):
    cells = "".join(
        f'<div class="stat {esc(kind)}">'
        f'<div class="stat-n">{esc(n)}</div>'
        f'<div class="stat-l">{esc(label)}</div>'
        '</div>'
        for n, label, kind in items
    )

    return f'<div class="stats">{cells}</div>'


def bars(counts):
    top = max(counts.values(), default=1) or 1
    rows = ""

    for key, label in BAR_ORDER:
        n = counts.get(key, 0)

        if n:
            rows += (
                '<div class="bar-row">'
                f'<div class="bar-label">{esc(label)}</div>'
                '<div class="bar-track">'
                f'<div class="bar-fill {esc(key)}" '
                f'style="width:{n/top*100:.0f}%"></div>'
                '</div>'
                f'<div class="bar-n">{n}</div>'
                '</div>'
            )

    return rows or '<div class="empty">No decisions yet.</div>'


def decision_row(decision, entity, attribute, value, reasoning):
    kind, label = DECISION_UI.get(
        decision, ("dup", decision)
    )

    pretty = attribute.replace("_", " ")

    return (
        '<div class="res">'
        f'<div class="res-chip">{chip(kind, label)}</div>'
        '<div class="res-main">'
        f'<b>{esc(entity)}</b> {esc(pretty)}: '
        f'<b>{esc(value)}</b>'
        f'<div class="res-why">{esc(reasoning)}</div>'
        '</div></div>'
    )


def claim_card(m):
    when = (
        f"Since {fmt_date(m['valid_from'])}"
        if m["valid_from"] else "Date unknown"
    )

    quote = (
        f'<div class="tl-ev">“{esc(m["evidence"])}”</div>'
        if m.get("evidence") else ""
    )

    return (
        '<div class="claim">'
        f'<div class="claim-value">{esc(m["value"])}</div>'
        f'<div class="tl-when">{esc(when)}</div>'
        f'<div class="tl-src">Source: {esc(m["source_name"])} '
        f'({esc(m["source_type"])})</div>'
        f'{quote}{confidence(m["confidence"])}'
        '</div>'
    )


def kv_rows(pairs):
    rows = "".join(
        f'<div class="kv"><div class="kv-k">{esc(k)}</div>'
        f'<div class="kv-v">{v}</div></div>'
        for k, v in pairs
    )

    return f'<div>{rows}</div>'

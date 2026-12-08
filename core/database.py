import re
import sqlite3
from datetime import datetime
from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    source_type TEXT NOT NULL,
    reliability REAL NOT NULL,
    doc_date TEXT,
    raw_text TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS memories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity TEXT NOT NULL,
    entity_key TEXT NOT NULL,
    attribute TEXT NOT NULL,
    attr_key TEXT NOT NULL,
    value TEXT NOT NULL,
    valid_from TEXT,
    valid_to TEXT,
    status TEXT NOT NULL,          -- current | historical | conflicted | rejected
    confidence REAL NOT NULL,
    evidence TEXT,
    source_id INTEGER NOT NULL,
    superseded_by INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

CREATE TABLE IF NOT EXISTS conflicts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    new_memory_id INTEGER,
    existing_memory_id INTEGER,
    conflict_type TEXT NOT NULL,   -- duplicate | contradiction | none
    decision TEXT NOT NULL,        -- replace | coexist | reject | flag | duplicate | insert
    reasoning TEXT,
    resolved INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
);
"""


def now():
    return datetime.now().isoformat(timespec="seconds")


def normalise(text):
    """'Server A' / 'server-a' / ' SERVER  a ' -> 'server_a'"""
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us use row["value"] like a dict
    return conn


def _run(sql, params=(), fetch=False):
    conn = get_conn()
    try:
        cur = conn.execute(sql, params)
        conn.commit()
        if fetch:
            return [dict(r) for r in cur.fetchall()]
        return cur.lastrowid
    finally:
        conn.close()


def init_db():
    conn = get_conn()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def reset_db():
    """Wipe everything. Used by tests and evaluation."""
    for table in ("conflicts", "memories", "sources"):
        _run(f"DELETE FROM {table}")


# ---------- sources ----------
def add_source(name, source_type, reliability, doc_date=None, raw_text=""):
    return _run(
        "INSERT INTO sources (name, source_type, reliability, doc_date, raw_text, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (name, source_type, reliability, doc_date, raw_text, now()),
    )


def get_source(source_id):
    rows = _run("SELECT * FROM sources WHERE id = ?", (source_id,), fetch=True)
    return rows[0] if rows else None


# ---------- memories ----------
def add_memory(entity, attribute, value, source_id, valid_from=None,
               evidence="", confidence=0.5, status="current"):
    return _run(
        "INSERT INTO memories (entity, entity_key, attribute, attr_key, value, valid_from, "
        "status, confidence, evidence, source_id, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (entity, normalise(entity), attribute, normalise(attribute), value,
         valid_from, status, confidence, evidence, source_id, now()),
    )


def get_memories(entity_key=None, attr_key=None, status=None):
    sql = ("SELECT m.*, s.name AS source_name, s.source_type, s.reliability "
           "FROM memories m JOIN sources s ON m.source_id = s.id WHERE 1=1")
    params = []
    if entity_key:
        sql += " AND m.entity_key = ?"
        params.append(entity_key)
    if attr_key:
        sql += " AND m.attr_key = ?"
        params.append(attr_key)
    if status:
        sql += " AND m.status = ?"
        params.append(status)
    sql += " ORDER BY m.valid_from"
    return _run(sql, params, fetch=True)


def set_status(memory_id, status, valid_to=None, superseded_by=None):
    _run("UPDATE memories SET status = ?, valid_to = ?, superseded_by = ? WHERE id = ?",
         (status, valid_to, superseded_by, memory_id))


def set_confidence(memory_id, confidence):
    _run("UPDATE memories SET confidence = ? WHERE id = ?", (confidence, memory_id))


# ---------- conflicts ----------
def log_conflict(new_memory_id, existing_memory_id, conflict_type, decision, reasoning=""):
    return _run(
        "INSERT INTO conflicts (new_memory_id, existing_memory_id, conflict_type, "
        "decision, reasoning, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (new_memory_id, existing_memory_id, conflict_type, decision, reasoning, now()),
    )


def get_conflicts():
    return _run("SELECT * FROM conflicts ORDER BY id DESC", fetch=True)

def get_memory(memory_id):
    rows = _run(
        "SELECT m.*, s.name AS source_name, s.source_type, s.reliability "
        "FROM memories m JOIN sources s ON m.source_id = s.id WHERE m.id = ?",
        (memory_id,), fetch=True)
    return rows[0] if rows else None


def count_corroborations(memory_id):
    """How many DIFFERENT sources repeated this same fact (evidence-based)."""
    rows = _run(
        "SELECT COUNT(DISTINCT s.name) AS n "
        "FROM conflicts c "
        "JOIN memories m ON c.new_memory_id = m.id "
        "JOIN sources s ON m.source_id = s.id "
        "WHERE c.existing_memory_id = ? AND c.decision = 'duplicate' "
        "AND s.name != (SELECT s2.name FROM memories m2 "
        "               JOIN sources s2 ON m2.source_id = s2.id WHERE m2.id = ?)",
        (memory_id, memory_id), fetch=True)
    return rows[0]["n"]

def get_entities():
    """Every entity we know about (one row per entity_key)."""
    rows = _run("SELECT DISTINCT entity, entity_key FROM memories ORDER BY entity", fetch=True)
    unique = {}
    for r in rows:
        unique.setdefault(r["entity_key"], r)
    return list(unique.values())

def get_stats():
    """Numbers for the overview dashboard."""
    st_rows = _run("SELECT status, COUNT(*) AS n FROM memories GROUP BY status", fetch=True)
    by_status = {r["status"]: r["n"] for r in st_rows}
    d_rows = _run("SELECT decision, COUNT(*) AS n FROM conflicts GROUP BY decision", fetch=True)
    by_decision = {r["decision"]: r["n"] for r in d_rows}
    c_rows = _run("SELECT COUNT(*) AS n FROM conflicts WHERE conflict_type = 'contradiction'",
                  fetch=True)
    a_rows = _run("SELECT AVG(confidence) AS a FROM memories "
                  "WHERE status IN ('current', 'historical', 'conflicted')", fetch=True)
    return {
        "by_status": by_status,
        "by_decision": by_decision,
        "contradictions": c_rows[0]["n"],
        "avg_confidence": a_rows[0]["a"] or 0.0,
        "total": sum(by_status.values()),
    }

def mark_conflicts_resolved(memory_ids):
    if not memory_ids:
        return
    marks = ",".join("?" * len(memory_ids))
    _run(f"UPDATE conflicts SET resolved = 1 "
         f"WHERE new_memory_id IN ({marks}) OR existing_memory_id IN ({marks})",
         tuple(memory_ids) * 2)


def get_corroborations(memory_id):
    """Other sources that repeated this same fact."""
    return _run(
        "SELECT m.id, m.value, m.evidence, m.valid_from, s.name AS source_name, "
        "s.source_type, s.reliability "
        "FROM conflicts c "
        "JOIN memories m ON c.new_memory_id = m.id "
        "JOIN sources s ON m.source_id = s.id "
        "WHERE c.existing_memory_id = ? AND c.decision = 'duplicate'",
        (memory_id,), fetch=True)


def get_conflicts_for(memory_id):
    """Every engine decision that involved this memory (its audit trail)."""
    return _run("SELECT * FROM conflicts WHERE new_memory_id = ? OR existing_memory_id = ? "
                "ORDER BY id", (memory_id, memory_id), fetch=True)
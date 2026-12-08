import re
from config import SOURCE_RELIABILITY
from core import database as db
from core.extractor import extract_facts
from core.conflict_engine import process_fact


def chunk_text(text, max_chars=500):
    """Split a document into sentence-based chunks small enough for the LLM."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks, current = [], ""
    for s in sentences:
        if current and len(current) + len(s) + 1 > max_chars:
            chunks.append(current)
            current = s
        else:
            current = f"{current} {s}".strip()
    if current:
        chunks.append(current)
    return chunks


def add_knowledge(text, source_name, source_type, doc_date):
    """Raw text -> source record -> LLM extraction (per chunk) -> conflict engine."""
    reliability = SOURCE_RELIABILITY.get(source_type, 0.40)
    source_id = db.add_source(source_name, source_type, reliability, doc_date, text)
    results = []
    for chunk in chunk_text(text):
        for fact in extract_facts(chunk, doc_date):
            res = process_fact(fact, source_id)
            res["fact"] = fact
            results.append(res)
    return results
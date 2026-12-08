import re
import calendar
from core import database as db

MONTHS = {name.lower(): i for i, name in enumerate(calendar.month_name) if name}
CURRENT_WORDS = {"currently", "current", "now", "today", "latest", "present"}
HISTORY_WORDS = {"previously", "previous", "before", "earlier", "history", "historical",
                 "formerly", "past", "was", "were", "originally", "old"}
VISIBLE = ("current", "conflicted", "historical")   # rejected/duplicate rows are not answers


# ---------- understanding the question ----------
def detect_mode(question):
    """Returns (mode, as_of_date). mode = 'as_of' | 'current' | 'history'."""
    q = question.lower()

    m = re.search(r"\b\d{4}-\d{2}-\d{2}\b", q)                       # e.g. 2026-03-15
    if m:
        return "as_of", m.group(0)

    m = re.search(r"\b(" + "|".join(MONTHS) + r")\s+(\d{4})\b", q)   # e.g. January 2026
    if m:
        month, year = MONTHS[m.group(1)], int(m.group(2))
        last_day = calendar.monthrange(year, month)[1]
        return "as_of", f"{year:04d}-{month:02d}-{last_day:02d}"     # end of that month

    words = set(re.findall(r"[a-z]+", q))
    if words & CURRENT_WORDS:
        return "current", None
    if words & HISTORY_WORDS:
        return "history", None
    return "current", None                                           # default: present


def find_entity(question):
    """Find which known entity the question mentions (longest match wins)."""
    text = " ".join(re.findall(r"[a-z0-9]+", question.lower()))
    best = None
    for e in db.get_entities():
        words = e["entity_key"].replace("_", " ")
        if re.search(rf"\b{re.escape(words)}\b", text):
            if best is None or len(words) > len(best["entity_key"]):
                best = e
    return best


def pick_attributes(question, entity_key):
    """Which attribute(s) is the question about? Score by word overlap with attr names."""
    tokens = set(re.findall(r"[a-z0-9]+", question.lower()))
    attrs = {m["attr_key"]: m["attribute"] for m in db.get_memories(entity_key=entity_key)}
    scores = {key: len(set(key.split("_")) & tokens) for key in attrs}
    best = max(scores.values(), default=0)
    if best == 0:
        return list(attrs.items())          # no attribute mentioned -> summarise everything
    return [(k, attrs[k]) for k, s in scores.items() if s == best]


# ---------- building answers ----------
def _detail(m):
    since = f"valid from {m['valid_from']}" if m["valid_from"] else "start date unknown"
    if m["valid_to"]:
        since += f" until {m['valid_to']}"
    return (f"{since}; source: {m['source_name']} ({m['source_type']}); "
            f"confidence {m['confidence']:.2f}")


def _answer_current(entity, attr, mems):
    cur = [m for m in mems if m["status"] == "current"]
    conf = [m for m in mems if m["status"] == "conflicted"]
    hist = [m for m in mems if m["status"] == "historical"]
    lines = []

    if conf:
        status = "unresolved"
        lines.append(f"UNRESOLVED: {len(conf)} sources disagree about {entity}'s {attr}, "
                     f"and the evidence cannot show which is current:")
        lines += [f"  - {m['value']} ({_detail(m)})" for m in conf]
    elif cur:
        status = "answered"
        m = cur[0]
        lines.append(f"{entity}'s {attr} is currently **{m['value']}**.")
        lines.append(f"  Evidence: {_detail(m)}")
        n = db.count_corroborations(m["id"])
        if n:
            lines.append(f"  Also reported by {n} other source(s).")
    else:
        status = "answered"
        lines.append(f"No currently valid value is recorded for {entity}'s {attr}.")

    if hist:
        lines.append("Previously:")
        lines += [f"  - {m['value']} ({_detail(m)})" for m in hist]
    return status, lines


def _answer_history(entity, attr, mems):
    lines = [f"History of {entity}'s {attr} (oldest first):"]
    for m in mems:
        lines.append(f"  - [{m['status']}] {m['value']} ({_detail(m)})")
    if any(m["status"] == "conflicted" for m in mems):
        lines.append("Note: some of these claims are in unresolved conflict.")
    return "answered", lines


def _valid_at(m, date):
    if not m["valid_from"] or m["valid_from"] > date:
        return False
    return m["valid_to"] is None or m["valid_to"] > date


def _answer_as_of(entity, attr, mems, date):
    hits = [m for m in mems if _valid_at(m, date)]
    if not hits:
        return "not_found", [f"No recorded value for {entity}'s {attr} was valid on {date}."]
    if len({m["value"] for m in hits}) > 1:
        lines = [f"UNRESOLVED: on {date}, sources disagree about {entity}'s {attr}:"]
        lines += [f"  - {m['value']} ({_detail(m)})" for m in hits]
        return "unresolved", lines
    m = hits[0]
    return "answered", [f"On {date}, {entity}'s {attr} was **{m['value']}**.",
                        f"  Evidence: {_detail(m)}"]


# ---------- main entry point ----------
def ask(question):
    mode, as_of = detect_mode(question)
    entity = find_entity(question)

    if entity is None:
        names = [e["entity"] for e in db.get_entities()]
        if not names:
            text = "Memory is empty, so there is nothing to answer from yet. Add a memory first."
        else:
            text = (f"I couldn't match that to anything in memory. I know about: {', '.join(names)}. "
                    f"Try asking about one of them, for example: What is {names[0]} currently running?")
        return {"mode": mode, "as_of": as_of, "entity": None, "status": "not_found",
                "answer_text": text, "groups": [], "evidence": []}

    all_lines, evidence, groups, statuses = [], [], [], []
    for attr_key, attr_name in pick_attributes(question, entity["entity_key"]):
        mems = [m for m in db.get_memories(entity["entity_key"], attr_key)
                if m["status"] in VISIBLE]
        pretty = attr_name.replace("_", " ")

        if mode == "as_of":
            status, lines = _answer_as_of(entity["entity"], pretty, mems, as_of)
        elif mode == "history":
            status, lines = _answer_history(entity["entity"], pretty, mems)
        else:
            status, lines = _answer_current(entity["entity"], pretty, mems)

        group_evidence = [{
            "memory_id": m["id"], "attribute": pretty, "value": m["value"],
            "status": m["status"], "valid_from": m["valid_from"], "valid_to": m["valid_to"],
            "confidence": m["confidence"], "source": m["source_name"],
            "source_type": m["source_type"], "evidence": m["evidence"],
            "corroborations": db.count_corroborations(m["id"]),
        } for m in mems]

        statuses.append(status)
        all_lines += lines
        evidence += group_evidence
        groups.append({"attribute": pretty, "status": status,
                       "headline": lines[0], "evidence": group_evidence})

    overall = ("unresolved" if "unresolved" in statuses
               else "answered" if "answered" in statuses else "not_found")
    return {"mode": mode, "as_of": as_of, "entity": entity["entity"], "status": overall,
            "answer_text": "\n".join(all_lines), "groups": groups, "evidence": evidence}
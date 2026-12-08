import json
import re
from core.llm import ask_llm

PREFERRED_ATTRIBUTES = [
    "python_version", "operating_system", "ip_address", "owner",
    "location", "status", "database_version", "ram", "cpu", "role",
]

PROMPT = """You are a fact extraction system for IT infrastructure documentation.

Extract every fact of the form (entity, attribute, value) from the text.

Rules:
- entity = the thing the fact is about (e.g. "Server A").
- attribute = a short snake_case name. Prefer one of: __ATTRS__. Only invent a new one if none fits.
- value = ONLY the value itself, e.g. "3.12" not "Python 3.12".
- evidence = the exact sentence the fact came from.
- Extract only what the text says. Never invent facts.
- If there are no facts, return {"facts": []}.

Example text: "Server B runs Ubuntu 22.04 and is owned by the DevOps team."
Example output:
{"facts": [
  {"entity": "Server B", "attribute": "operating_system", "value": "Ubuntu 22.04", "evidence": "Server B runs Ubuntu 22.04 and is owned by the DevOps team."},
  {"entity": "Server B", "attribute": "owner", "value": "DevOps team", "evidence": "Server B runs Ubuntu 22.04 and is owned by the DevOps team."}
]}

Example text: "Server A was upgraded to Python 3.12."
Example output:
{"facts": [
  {"entity": "Server A", "attribute": "python_version", "value": "3.12", "evidence": "Server A was upgraded to Python 3.12."}
]}

Now extract from this text. Return only JSON.

Text: "__TEXT__"
"""


def parse_json(raw):
    """Try hard to get a dict out of messy model output. Returns None if impossible."""
    try:
        return json.loads(raw)
    except Exception:
        pass
    match = re.search(r"\{.*\}", raw, re.DOTALL)   # grab from first { to last }
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            pass
    return None


def clean_facts(data, doc_date):
    """Validate the parsed JSON and return a clean list of fact dicts."""
    if isinstance(data, dict):
        items = data.get("facts", [])
    elif isinstance(data, list):
        items = data
    else:
        return []

    facts = []
    for item in items:
        if not isinstance(item, dict):
            continue
        entity = str(item.get("entity", "")).strip()
        attribute = str(item.get("attribute", "")).strip()
        value = str(item.get("value", "")).strip()
        if not (entity and attribute and value):
            continue                      # skip incomplete facts
        facts.append({
            "entity": entity,
            "attribute": attribute.lower().replace(" ", "_"),
            "value": value,
            "evidence": str(item.get("evidence", "")).strip(),
            "valid_from": doc_date,       # from the SOURCE date, not the LLM
        })
    return facts


def extract_facts(text, doc_date=None, retries=1):
    """Text in -> list of structured facts out."""
    prompt = PROMPT.replace("__ATTRS__", ", ".join(PREFERRED_ATTRIBUTES)).replace("__TEXT__", text)
    for _ in range(retries + 1):
        raw = ask_llm(prompt, json_mode=True)
        data = parse_json(raw)
        if data is not None:
            return clean_facts(data, doc_date)
    return []                             # both attempts failed
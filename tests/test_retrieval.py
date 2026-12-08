import os
os.environ["MEMORA_DB"] = "data/test_memora.db"
from config import SOURCE_RELIABILITY
from core.database import init_db, reset_db, add_source
from core.conflict_engine import process_fact
from core.retrieval import ask

init_db()
reset_db()


def feed(entity, attr, value, date, src_name, src_type):
    sid = add_source(src_name, src_type, SOURCE_RELIABILITY[src_type], date)
    process_fact({"entity": entity, "attribute": attr, "value": value,
                  "valid_from": date, "evidence": f"{entity} {attr} is {value}"}, sid)


def show(q):
    r = ask(q)
    print(f"\nQ: {q}\n[{r['mode']} | {r['status']}]\n{r['answer_text']}")
    return r


feed("Server A", "python_version", "3.10", "2026-01-10", "IT Documentation", "official_doc")
feed("Server A", "python_version", "3.12", "2026-12-05", "Infrastructure Update", "infra_update")
feed("Server A", "python_version", "Python 3.12", "2026-12-06", "Ops Email", "email")
feed("Server A", "operating_system", "Ubuntu 22.04", "2026-03-01", "IT Documentation", "official_doc")

# 1. Current question
r = show("Which Python version does Server A currently use?")
assert r["mode"] == "current" and r["status"] == "answered"
assert "3.12" in r["answer_text"] and "3.10" in r["answer_text"]
assert "Infrastructure Update" in r["answer_text"]

# 2. Past question with a date
r = show("What Python version did Server A use in January 2026?")
assert r["mode"] == "as_of" and "3.10" in r["answer_text"] and "3.12" not in r["answer_text"]

# 3. History question
r = show("Show the history of Server A's Python version")
assert r["mode"] == "history" and "3.10" in r["answer_text"] and "3.12" in r["answer_text"]

# 4. Different attribute
r = show("What operating system does Server A use?")
assert "Ubuntu" in r["answer_text"]

# 5. Unknown entity
r = show("Which Python version does Server Z use?")
assert r["status"] == "not_found"

# 6. Now introduce the conflicting wiki claim
feed("Server A", "python_version", "3.11", "2026-12-08", "Legacy Wiki Page", "wiki")
r = show("Which Python version does Server A currently use?")
assert r["status"] == "unresolved"
assert "3.12" in r["answer_text"] and "3.11" in r["answer_text"]

print("\nAll Stage 4 checks passed ✅")
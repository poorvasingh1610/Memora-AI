import os
os.environ["MEMORA_DB"] = "data/test_memora.db"
from core.database import init_db, reset_db
from core.pipeline import add_knowledge

init_db()
reset_db()

steps = [
    ("Server A is running Python 3.10.", "IT Documentation", "official_doc", "2026-01-10", "insert"),
    ("Server A was upgraded to Python 3.12.", "Infrastructure Update", "infra_update", "2026-12-05", "replace"),
    ("Server A is running Python 3.11.", "Legacy Wiki Page", "wiki", "2026-12-08", "flag"),
]

for text, name, stype, date, expected in steps:
    results = add_knowledge(text, name, stype, date)
    print(f"{text}\n   -> {[r['decision'] for r in results]}")
    assert results and results[0]["decision"] == expected, f"expected {expected}, got {results}"

print("\nEnd-to-end demo works ✅")
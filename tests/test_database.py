import os
os.environ["MEMORA_DB"] = "data/test_memora.db"
from core.database import (init_db, reset_db, add_source, add_memory,
                           get_memories, set_status, log_conflict, normalise)

init_db()
reset_db()

# Input 1: January
s1 = add_source("IT Documentation", "official_doc", 0.90, "2026-01-10")
m1 = add_memory("Server A", "Python version", "3.10", s1,
                valid_from="2026-01-10", evidence="Server A is running Python 3.10.",
                confidence=0.85)

# Input 2: December (we do the "replace" by hand for now)
s2 = add_source("Infrastructure Update", "infra_update", 0.85, "2026-12-05")
m2 = add_memory("Server A", "python version", "3.12", s2,
                valid_from="2026-12-05", evidence="Server A was upgraded to Python 3.12.",
                confidence=0.85)
set_status(m1, "historical", valid_to="2026-12-05", superseded_by=m2)
log_conflict(m2, m1, "contradiction", "replace", "Newer, reliable source")

print("normalise check:", normalise("Server A"), "|", normalise("Python version"))
print()
for m in get_memories(entity_key="server_a"):
    print(m["id"], m["value"], m["status"], m["valid_from"], "->", m["valid_to"], "|", m["source_name"])

assert len(get_memories(entity_key="server_a", status="current")) == 1
assert get_memories(entity_key="server_a", status="current")[0]["value"] == "3.12"
assert get_memories(entity_key="server_a", status="historical")[0]["value"] == "3.10"
print("\nAll Stage 1 checks passed ✅")
import os
os.environ["MEMORA_DB"] = "data/test_memora.db"

from config import SOURCE_RELIABILITY
from core.database import init_db, reset_db, add_source, get_memories
from core.conflict_engine import process_fact
from core.resolution import keep, reject

init_db()


def feed(value, date, src_name, src_type):
    sid = add_source(src_name, src_type, SOURCE_RELIABILITY[src_type], date)
    return process_fact({"entity": "Server A", "attribute": "python_version", "value": value,
                         "valid_from": date, "evidence": f"Server A runs {value}"}, sid)


def setup():
    """3.10 (Jan) -> 3.12 (Dec 5) replaces it -> 3.11 (Dec 8, wiki) causes a flag."""
    reset_db()
    feed("3.10", "2026-01-10", "IT Documentation", "official_doc")
    id_312 = feed("3.12", "2026-12-05", "Infrastructure Update", "infra_update")["new_memory_id"]
    r = feed("3.11", "2026-12-08", "Legacy Wiki Page", "wiki")
    assert r["decision"] == "flag"
    return id_312, r["new_memory_id"]


def vals(status):
    return sorted(m["value"] for m in get_memories("server_a", "python_version", status))


# A: person keeps 3.12 -> 3.11 rejected
id_312, id_311 = setup()
keep(id_312)
assert vals("current") == ["3.12"] and vals("rejected") == ["3.11"]
assert vals("historical") == ["3.10"] and vals("conflicted") == []
print("A: keep 3.12 works")

# B: person keeps 3.11 -> 3.12 becomes history (it was older)
id_312, id_311 = setup()
keep(id_311)
assert vals("current") == ["3.11"] and vals("historical") == ["3.10", "3.12"]
assert vals("conflicted") == []
print("B: keep 3.11 works")

# C: person rejects 3.11 -> 3.12 is the only claim left, so it becomes current
id_312, id_311 = setup()
reject(id_311)
assert vals("current") == ["3.12"] and vals("rejected") == ["3.11"]
print("C: reject 3.11 works")

print("\nAll Stage 6 resolution checks passed ✅")
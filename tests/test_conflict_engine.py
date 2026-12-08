import os
os.environ["MEMORA_DB"] = "data/test_memora.db"
from config import SOURCE_RELIABILITY
from core.database import init_db, reset_db, add_source, get_memories, get_memory
from core.conflict_engine import process_fact

init_db()
reset_db()


def feed(label, expected, entity, attr, value, date, src_name, src_type):
    sid = add_source(src_name, src_type, SOURCE_RELIABILITY[src_type], date)
    fact = {"entity": entity, "attribute": attr, "value": value,
            "valid_from": date, "evidence": f"{entity} {attr} is {value}"}
    result = process_fact(fact, sid)
    print(f"{label:<26} -> {result['decision']:<10} | {result['reasoning']}")
    assert result["decision"] == expected, f"expected {expected}, got {result['decision']}"
    return result


def values(entity_key, attr_key, status):
    return sorted(m["value"] for m in get_memories(entity_key, attr_key, status))


print("--- Demo scenario: Server A ---")
feed("1. Jan, official doc", "insert", "Server A", "python_version", "3.10",
     "2026-01-10", "IT Documentation", "official_doc")

r2 = feed("2. Dec, infra update", "replace", "Server A", "python_version", "3.12",
          "2026-12-05", "Infrastructure Update", "infra_update")
assert values("server_a", "python_version", "current") == ["3.12"]
assert values("server_a", "python_version", "historical") == ["3.10"]

feed("3. Ops email repeats it", "duplicate", "Server A", "python_version", "Python 3.12",
     "2026-12-06", "Ops Email", "email")
assert get_memory(r2["new_memory_id"])["confidence"] == 0.90   # 0.85 + 0.05 corroboration

feed("4. Wiki says 3.11", "flag", "Server A", "python_version", "3.11",
     "2026-12-08", "Legacy Wiki Page", "wiki")
assert values("server_a", "python_version", "conflicted") == ["3.11", "3.12"]
assert values("server_a", "python_version", "historical") == ["3.10"]

feed("5. Different attribute", "insert", "Server A", "operating_system", "Ubuntu 22.04",
     "2026-03-01", "IT Documentation", "official_doc")

print("\n--- Other decision types ---")
feed("6a. Server B baseline", "insert", "Server B", "python_version", "3.9",
     "2026-01-10", "IT Documentation", "official_doc")
feed("6b. Weak source rejected", "reject", "Server B", "python_version", "3.8",
     "2026-12-09", "Someone's note", "user_input")
assert values("server_b", "python_version", "current") == ["3.9"]
assert values("server_b", "python_version", "rejected") == ["3.8"]

feed("7a. Server C baseline", "insert", "Server C", "python_version", "3.12",
     "2026-12-05", "Infrastructure Update", "infra_update")
feed("7b. Outdated info", "coexist", "Server C", "python_version", "3.10",
     "2026-01-15", "Old Wiki", "wiki")
assert values("server_c", "python_version", "current") == ["3.12"]
assert values("server_c", "python_version", "historical") == ["3.10"]

feed("8a. Server D baseline", "insert", "Server D", "python_version", "3.12",
     "2026-01-10", "IT Documentation", "official_doc")
feed("8b. More specific value", "modify", "Server D", "python_version", "3.12.4",
     "2026-12-05", "Infrastructure Update", "infra_update")
assert values("server_d", "python_version", "current") == ["3.12.4"]
assert values("server_d", "python_version", "historical") == ["3.12"]

print("\nAll Stage 3 checks passed ✅")
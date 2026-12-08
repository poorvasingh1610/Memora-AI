import os
os.environ["MEMORA_DB"] = "data/test_memora.db"
import time
from core.llm import check_ollama
from core.extractor import extract_facts

ok, msg = check_ollama()
print(msg)
assert ok, msg

cases = [
    ("Server A is running Python 3.10.", "2026-01-10"),
    ("Server A was upgraded to Python 3.12.", "2026-12-05"),
    ("Server A is running Python 3.11.", "2026-12-08"),
    ("Server B runs Ubuntu 22.04 and is owned by the DevOps team.", "2026-03-01"),
]

for text, date in cases:
    start = time.time()
    facts = extract_facts(text, doc_date=date)
    print(f"\n[{time.time() - start:.1f}s] {text}")
    for f in facts:
        print("   ", f["entity"], "|", f["attribute"], "|", f["value"], "|", f["valid_from"])

# Core checks for the demo scenario
f1 = extract_facts("Server A is running Python 3.10.", "2026-01-10")
f2 = extract_facts("Server A was upgraded to Python 3.12.", "2026-12-05")
assert len(f1) == 1 and "3.10" in f1[0]["value"], f1
assert len(f2) == 1 and "3.12" in f2[0]["value"], f2
assert f1[0]["attribute"] == f2[0]["attribute"], "attribute names differ, which would break conflict detection"
print("\nAll Stage 2 checks passed ✅")
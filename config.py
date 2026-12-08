import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = Path(os.environ.get("MEMORA_DB", str(DATA_DIR / "memora.db")))
CHROMA_DIR = DATA_DIR / "chroma"

OLLAMA_MODEL = "llama3.2:3b"
EMBED_MODEL = "all-MiniLM-L6-v2"

# HEURISTIC reliability by source type (our own assumption, not measured)
SOURCE_RELIABILITY = {
    "official_doc": 0.90,
    "infra_update": 0.85,
    "wiki": 0.60,
    "email": 0.50,
    "user_input": 0.40,
}
# ---- Conflict engine thresholds (HEURISTIC: our own design choices, not measured) ----
REPLACE_TOLERANCE = -0.15   # new source may be up to 0.15 less reliable and still replace
REJECT_GAP = -0.40          # if new source is 0.40+ less reliable, reject it

# ---- Confidence formula (HEURISTIC) ----
CORROBORATION_BONUS = 0.05      # per independent source that repeats the fact
MAX_CORROBORATION_BONUS = 0.15
CONFLICT_PENALTY = 0.20         # subtracted while a conflict is unresolved
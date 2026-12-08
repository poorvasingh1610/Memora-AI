from config import SOURCE_RELIABILITY
from core import database as db
from core.conflict_engine import process_fact

DEMO_STEPS = [
    ("Server A", "python_version", "3.10", "2026-01-10", "IT Documentation", "official_doc",
     "Server A is running Python 3.10."),
    ("Server A", "python_version", "3.12", "2026-12-05", "Infrastructure Update", "infra_update",
     "Server A was upgraded to Python 3.12."),
    ("Server A", "python_version", "Python 3.12", "2026-12-06", "Ops Email", "email",
     "Ops confirms Server A runs Python 3.12."),
    ("Server A", "operating_system", "Ubuntu 22.04", "2026-03-01", "IT Documentation", "official_doc",
     "Server A runs Ubuntu 22.04."),
]


def load_demo():
    """Wipes the database and loads the Server A example."""
    db.reset_db()
    for entity, attr, value, date, src_name, src_type, evidence in DEMO_STEPS:
        sid = db.add_source(src_name, src_type, SOURCE_RELIABILITY[src_type], date, evidence)
        process_fact({"entity": entity, "attribute": attr, "value": value,
                      "valid_from": date, "evidence": evidence}, sid)
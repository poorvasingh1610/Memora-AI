from core import database as db
from core.conflict_engine import refresh_confidence


def _open_group(memory):
    """All unresolved claims about the same entity + attribute."""
    return [m for m in db.get_memories(memory["entity_key"], memory["attr_key"])
            if m["status"] in ("current", "conflicted")]


def keep(memory_id):
    """A person says: this value is the correct current one."""
    winner = db.get_memory(memory_id)
    group = _open_group(winner)
    touched = [m["id"] for m in group]

    for m in group:
        if m["id"] == memory_id:
            continue
        older = m["valid_from"] and winner["valid_from"] and m["valid_from"] < winner["valid_from"]
        if older:
            db.set_status(m["id"], "historical", valid_to=winner["valid_from"],
                          superseded_by=memory_id)
        else:
            db.set_status(m["id"], "rejected")

    db.set_status(memory_id, "current")
    db.log_conflict(memory_id, None, "manual", "manual_keep",
                    f"A person confirmed {winner['value']} as the current value.")
    db.mark_conflicts_resolved(touched)
    for mid in touched:
        refresh_confidence(mid)


def reject(memory_id):
    """A person says: this claim is wrong."""
    target = db.get_memory(memory_id)
    others = [m for m in _open_group(target) if m["id"] != memory_id]

    db.set_status(memory_id, "rejected")
    db.log_conflict(memory_id, None, "manual", "manual_reject",
                    f"A person rejected {target['value']} as incorrect.")

    if len(others) == 1 and others[0]["status"] == "conflicted":
        db.set_status(others[0]["id"], "current")     # only one claim left

    touched = [memory_id] + [m["id"] for m in others]
    db.mark_conflicts_resolved(touched)
    for mid in touched:
        refresh_confidence(mid)
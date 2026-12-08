import re
from config import REPLACE_TOLERANCE, REJECT_GAP
from core import database as db
from core.confidence import compute_confidence


def normalise_value(value):
    """'Python 3.12' / 'v3.12' / '3.12.' -> '3.12'"""
    v = value.lower().strip().rstrip(".")
    v = re.sub(r"^python\s*", "", v)
    v = re.sub(r"^v(?=\d)", "", v)
    return v.strip()


def is_refinement(old, new):
    """'3.12' -> '3.12.4' means the new value is just more specific."""
    return new.startswith(old + ".")


def decide(old_value, old_date, old_rel, new_value, new_date, new_rel):
    """
    Pure decision logic: no database, no LLM. Easy to unit-test.
    Returns (decision, reasoning). Dates are 'YYYY-MM-DD' strings or None.
    """
    gap = round(new_rel - old_rel, 2)   # positive = new source is more reliable

    if gap <= REJECT_GAP:
        return "reject", (f"New source is much less reliable (gap {gap:+.2f}); "
                          f"not trusted against the existing fact.")

    if old_date and new_date:
        if new_date < old_date:
            return "coexist", (f"New fact is older ({new_date} < {old_date}); "
                               f"kept as historical information.")
        if new_date > old_date and gap >= REPLACE_TOLERANCE:
            if is_refinement(old_value, new_value):
                return "modify", (f"New value is a more specific version of the old one "
                                  f"and is newer and reliable enough (gap {gap:+.2f}).")
            return "replace", (f"New fact is newer ({new_date} > {old_date}) and from a "
                               f"source that is reliable enough (gap {gap:+.2f}).")

    return "flag", (f"Cannot establish which value is current "
                    f"(old date {old_date}, new date {new_date}, reliability gap {gap:+.2f}). "
                    f"Needs manual review.")


def refresh_confidence(memory_id):
    m = db.get_memory(memory_id)
    conf = compute_confidence(m["reliability"],
                              db.count_corroborations(memory_id),
                              m["status"] == "conflicted")
    db.set_confidence(memory_id, conf)
    return conf


def process_fact(fact, source_id):
    """
    fact = {"entity", "attribute", "value", "valid_from", "evidence"}
    Applies the decision rules and updates the database.
    """
    source = db.get_source(source_id)
    rel_new = source["reliability"]
    date_new = fact.get("valid_from")
    value_norm = normalise_value(fact["value"])
    entity_key = db.normalise(fact["entity"])
    attr_key = db.normalise(fact["attribute"])

    def store(status, confidence):
        return db.add_memory(fact["entity"], fact["attribute"], fact["value"], source_id,
                             valid_from=date_new, evidence=fact.get("evidence", ""),
                             confidence=confidence, status=status)

    def finish(decision, new_id, old_id, conflict_type, reason):
        db.log_conflict(new_id, old_id, conflict_type, decision, reason)
        return {"decision": decision, "new_memory_id": new_id,
                "existing_memory_id": old_id, "reasoning": reason}

    base_conf = compute_confidence(rel_new, 0, False)
    actives = [m for m in db.get_memories(entity_key, attr_key)
               if m["status"] in ("current", "conflicted")]

    # Step 1: nothing stored yet
    if not actives:
        new_id = store("current", base_conf)
        return finish("insert", new_id, None, "none",
                      "No existing memory for this entity and attribute.")

    # Step 2: duplicate
    for m in actives:
        if normalise_value(m["value"]) == value_norm:
            new_id = store("duplicate", base_conf)
            res = finish("duplicate", new_id, m["id"], "duplicate",
                         f"Same value as memory #{m['id']}; recorded as corroborating evidence.")
            refresh_confidence(m["id"])    # after logging, so the new link is counted
            return res

    # Step 3: a conflict is already open -> this becomes another competing claim
    if len(actives) > 1 or actives[0]["status"] == "conflicted":
        new_id = store("conflicted", base_conf)
        res = finish("flag", new_id, actives[0]["id"], "contradiction",
                     "An unresolved conflict already exists; added as another competing claim.")
        for m in actives:
            refresh_confidence(m["id"])
        refresh_confidence(new_id)
        return res

    # Steps 4-7: one current memory with a different value
    old = actives[0]
    decision, reason = decide(normalise_value(old["value"]), old["valid_from"], old["reliability"],
                              value_norm, date_new, rel_new)

    if decision in ("replace", "modify"):
        new_id = store("current", base_conf)
        db.set_status(old["id"], "historical", valid_to=date_new, superseded_by=new_id)
    elif decision == "coexist":
        new_id = store("historical", base_conf)
        db.set_status(new_id, "historical", valid_to=old["valid_from"])
    elif decision == "reject":
        new_id = store("rejected", base_conf)
    else:  # flag
        new_id = store("conflicted", base_conf)
        db.set_status(old["id"], "conflicted")

    res = finish(decision, new_id, old["id"], "contradiction", reason)
    refresh_confidence(new_id)
    refresh_confidence(old["id"])
    return res
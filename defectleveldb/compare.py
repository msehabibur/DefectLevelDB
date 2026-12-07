"""The four-model check: pair each stored level with the model levels and count disagreements."""

FIELDS = ("energy", "defect", "charge")


def charge_key(pair):
    """Charge states of a transition as a set: "0/1+", "0/+1" and "+1/0" give the same key.

    Returns None when the pair is empty or "unstated".
    """
    states = []
    for part in str(pair).replace("−", "-").split("/"):
        part = part.strip()
        if part in ("", "unstated"):
            return None
        sign = -1 if "-" in part else 1
        states.append(sign * int(part.replace("+", "").replace("-", "") or 0))
    return frozenset(states)


def defect_key(name):
    """Defect name in one notation: spaces and underscores removed, lower case."""
    return str(name).replace(" ", "").replace("_", "").lower()


def count_disagreements(record, levels_by_model, tol=0.01):
    """Number of models that disagree with a stored record on energy, defect and charge.

    Each model's levels are searched for one within `tol` eV of the stored energy; the first
    match is compared. A model with no match disagrees on all three fields.
    """
    disagree = dict.fromkeys(FIELDS, 0)
    for levels in levels_by_model.values():
        match = [lv for lv in levels if abs(float(lv["energy_ev"]) - record["level_ev"]) <= tol]
        if not match:
            for field in FIELDS:
                disagree[field] += 1
            continue
        level = match[0]
        if defect_key(level["defect"]) != defect_key(record["defect_notation"]):
            disagree["defect"] += 1
        if charge_key(level["charge_pair"]) != charge_key(record["charge_transition"]):
            disagree["charge"] += 1
    return disagree


def in_database(disagree, threshold=3):
    """A level stays in the database unless `threshold` or more models disagree on one field."""
    return all(n < threshold for n in disagree.values())

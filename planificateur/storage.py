# storage.py
import os, json
from typing import Dict, List
from models import DAYS, Person, DayOpen, Rules, ShiftBlock
from timeutils import parse_hhmm, hhmm

DATA_DIR = "data"
STAFF_F = os.path.join(DATA_DIR, "staff.json")
OPEN_F  = os.path.join(DATA_DIR, "openings.json")
RULES_F = os.path.join(DATA_DIR, "rules.json")
PLAN_F  = os.path.join(DATA_DIR, "schedule.json")

def _ensure_dir():
    if not os.path.isdir(DATA_DIR): os.makedirs(DATA_DIR, exist_ok=True)

# Staff
def load_staff() -> List[Person]:
    try:
        with open(STAFF_F,"r",encoding="utf-8") as f:
            raw = json.load(f)
        return [Person(**r) for r in raw]
    except Exception:
        return []
def save_staff(staff: List[Person]):
    _ensure_dir()
    with open(STAFF_F,"w",encoding="utf-8") as f:
        json.dump([p.to_dict() for p in staff], f, ensure_ascii=False, indent=2)

# Openings
def load_openings() -> Dict[str, DayOpen]:
    try:
        with open(OPEN_F,"r",encoding="utf-8") as f:
            raw = json.load(f)
        out={}
        for d in DAYS:
            r = raw.get(d, {"open": False, "start": None, "end": None})
            out[d] = DayOpen(bool(r["open"]),
                             parse_hhmm(r["start"]) if r["start"] else None,
                             parse_hhmm(r["end"]) if r["end"] else None)
        return out
    except Exception:
        from datetime import time
        return {
            "Lundi": DayOpen(True, time(9,0), time(17,0)),
            "Mardi": DayOpen(True, time(9,0), time(17,0)),
            "Mercredi": DayOpen(True, time(9,0), time(17,0)),
            "Jeudi": DayOpen(True, time(9,0), time(17,0)),
            "Vendredi": DayOpen(True, time(9,0), time(17,0)),
            "Samedi": DayOpen(False, None, None),
            "Dimanche": DayOpen(False, None, None),
        }
def save_openings(opens: Dict[str, DayOpen]):
    _ensure_dir()
    d = {k: {"open": v.open, "start": hhmm(v.start), "end": hhmm(v.end)} for k,v in opens.items()}
    with open(OPEN_F,"w",encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

# Rules
def load_rules() -> Rules:
    try:
        with open(RULES_F,"r",encoding="utf-8") as f:
            raw = json.load(f) or {}
        defaults = Rules().__dict__.copy(); defaults.update(raw)
        return Rules(**defaults)
    except Exception:
        return Rules()
def save_rules(rules: Rules):
    _ensure_dir()
    with open(RULES_F,"w",encoding="utf-8") as f:
        json.dump(rules.__dict__, f, ensure_ascii=False, indent=2)

# Schedule
def load_schedule():
    try:
        with open(PLAN_F,"r",encoding="utf-8") as f:
            raw = json.load(f)
        out = {d: [] for d in DAYS}
        for d, rows in raw.items():
            out[d] = [ShiftBlock(r["person_id"], parse_hhmm(r["debut"]), parse_hhmm(r["fin"])) for r in rows]
        return out
    except Exception:
        return {d: [] for d in DAYS}
def save_schedule(plan):
    _ensure_dir()
    d = {k: [{"person_id": b.person_id, "debut": hhmm(b.start), "fin": hhmm(b.end)} for b in v] for k,v in plan.items()}
    with open(PLAN_F,"w",encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)

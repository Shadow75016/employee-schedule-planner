# timeutils.py
from datetime import datetime, time, timedelta
from typing import List

def parse_hhmm(txt: str) -> time:
    return datetime.strptime(txt.strip(), "%H:%M").time()

def hhmm(t: time | None) -> str | None:
    return None if t is None else f"{t.hour:02d}:{t.minute:02d}"

def add_minutes(t: time, minutes: int) -> time:
    return (datetime.combine(datetime.min, t) + timedelta(minutes=minutes)).time()

def hours_between(a: time, b: time) -> float:
    return (datetime.combine(datetime.min, b) - datetime.combine(datetime.min, a)).seconds / 3600.0

def clamp(a: time, b: time, x: time) -> time:
    return max(a, min(b, x))

def format_hdur(hours: float) -> str:
    total_min = int(round(hours * 60 / 5) * 5)
    h, m = divmod(total_min, 60)
    return f"{h}h{m:02d}"

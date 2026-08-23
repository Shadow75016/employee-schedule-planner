# models.py
from dataclasses import dataclass, asdict
from typing import Optional, List
from datetime import time

DAYS = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]

@dataclass
class Person:
    id: int
    name: str
    weekly_hours: int
    preferred_days: List[str]
    def to_dict(self): return asdict(self)

@dataclass
class DayOpen:
    open: bool
    start: Optional[time]
    end: Optional[time]

@dataclass
class Rules:
    # effectif cible constant (± tolérance)
    target_staffing: int = 3
    staff_tolerance: int = 1
    # postes réalistes
    min_shift_hours: float = 4.0
    max_shift_hours: float = 7.0

@dataclass
class ShiftBlock:
    person_id: int
    start: time
    end: time

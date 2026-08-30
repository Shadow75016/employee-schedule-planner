# scheduler.py
from typing import Dict, List, Set
from datetime import datetime, time
import pandas as pd

from models import DAYS, Person, DayOpen, Rules, ShiftBlock
from timeutils import hours_between, add_minutes

def weekly_open_hours(openings: Dict[str, DayOpen]) -> float:
    """Total d'heures d'ouverture sur la semaine."""
    return sum(hours_between(v.start, v.end) for v in openings.values() if v.open)

def _eligible(staff: List[Person], day: str) -> List[Person]:
    """Personnes éligibles ce jour (on respecte leurs jours préférés si possible)."""
    cand = [p for p in staff if (day in p.preferred_days or not p.preferred_days)]
    return cand if cand else staff[:]  # fallback si personne n’a explicitement ce jour

def generate_schedule(staff: List[Person], openings: Dict[str, DayOpen], rules: Rules):
    """
    Génère un planning:
      - effectif quasi constant (target_staffing ± tolerance)
      - ≥ 2 personnes au début et à la fin
      - au moins ~3 personnes différentes par jour si possible
      - postes entre min_shift_hours et max_shift_hours
      - pas de pauses automatiques (tu les gères en manuel sur le graphique)
    """
    plan: Dict[str, List[ShiftBlock]] = {d: [] for d in DAYS}
    if not staff: 
        return plan

    remaining = {p.id: float(p.weekly_hours) for p in staff}  # heures à placer
    days_worked: Dict[int, Set[str]] = {p.id: set() for p in staff}
    K = max(2, rules.target_staffing)  # effectif cible ≥ 2

    for day in DAYS:
        if not openings[day].open:
            continue

        o = openings[day]
        day_length = hours_between(o.start, o.end)
        cand = _eligible(staff, day)
        if not cand:
            continue

        # On découpe la journée en 2–3 segments réalistes d'après max_shift_hours
        seg_len = max(rules.min_shift_hours, min(rules.max_shift_hours, day_length / 2))
        segments = []
        t = o.start
        while t < o.end:
            end = add_minutes(t, int(seg_len * 60))
            if end > o.end:
                end = o.end
            segments.append((t, end))
            t = end

        # Sur chaque segment, placer K personnes en privilégiant la variété
        for (s, e) in segments:
            needed = K
            used_today = set(b.person_id for b in plan[day])

            def cand_score(p: Person):
                # Priorité: beaucoup d'heures restantes, peu de jours déjà travaillés
                return (-remaining[p.id], len(days_worked[p.id]), p.id)

            eligible_now = sorted([p for p in cand if remaining[p.id] > 0.25], key=cand_score)

            assigned = 0
            i = 0
            while assigned < needed and i < len(eligible_now):
                p = eligible_now[i]; i += 1
                # Encourage la diversité: si <3 personnes aujourd'hui et qu'on peut varier, évite la même
                if len(used_today) < 3 and p.id in used_today and len(eligible_now) >= 3:
                    continue
                # Durée posée sur ce segment
                dur = min(rules.max_shift_hours, hours_between(s, e), remaining[p.id])
                if dur < rules.min_shift_hours and remaining[p.id] >= rules.min_shift_hours:
                    dur = rules.min_shift_hours
                if dur <= 0.25:
                    continue

                end_dt = add_minutes(s, int(dur * 60))
                plan[day].append(ShiftBlock(p.id, s, end_dt))
                remaining[p.id] = max(0.0, remaining[p.id] - dur)
                days_worked[p.id].add(day)
                used_today.add(p.id)
                assigned += 1

        # Tolérance: on peut ajouter jusqu'à staff_tolerance personnes au milieu pour coller aux objectifs
        if rules.staff_tolerance > 0 and segments:
            mid_index = len(segments) // 2
            s, e = segments[mid_index]
            extra = 0
            for p in sorted(cand, key=lambda x: -remaining[x.id]):
                if remaining[p.id] < 0.5:
                    continue
                if extra >= rules.staff_tolerance:
                    break
                dur = min(rules.max_shift_hours / 2, hours_between(s, e), remaining[p.id])
                if dur <= 0.25:
                    continue
                end_dt = add_minutes(s, int(dur * 60))
                plan[day].append(ShiftBlock(p.id, s, end_dt))
                remaining[p.id] -= dur
                days_worked[p.id].add(day)
                extra += 1

        # Fusion par personne si blocs contigus
        merged: Dict[int, List[ShiftBlock]] = {}
        for b in sorted(plan[day], key=lambda x: (x.person_id, x.start, x.end)):
            if b.person_id not in merged:
                merged[b.person_id] = [b]
            else:
                last = merged[b.person_id][-1]
                if last.end == b.start:
                    merged[b.person_id][-1] = ShiftBlock(b.person_id, last.start, b.end)
                else:
                    merged[b.person_id].append(b)
        plan[day] = [x for arr in merged.values() for x in arr]

        # Sécurité: garantir ≥2 personnes au tout début et à la toute fin (si possible)
        if len(segments) >= 1:
            s0, e0 = segments[0]
            sn, en = segments[-1]
            for (s_check, e_check) in [(s0, add_minutes(s0, 30)), (add_minutes(en, -30), en)]:
                actifs = sum(1 for b in plan[day] if not (b.end <= s_check or b.start >= e_check))
                while actifs < 2:
                    # ajoute la 1ère personne avec le plus d'heures restantes
                    p = next((pp for pp in sorted(staff, key=lambda x: -remaining[x.id]) if remaining[pp.id] >= 0.5), None)
                    if not p:
                        break
                    end_dt = add_minutes(s_check, 30)
                    plan[day].append(ShiftBlock(p.id, s_check, end_dt))
                    remaining[p.id] -= 0.5
                    actifs += 1

    return plan

def compute_hours_table(plan: Dict[str, List[ShiftBlock]], staff: List[Person]) -> pd.DataFrame:
    """Tableau hebdo par personne, avec écart (heures sup/retirées)."""
    id2name = {p.id: p.name for p in staff}
    target = {p.id: float(p.weekly_hours) for p in staff}
    by = {p.id: {d: 0.0 for d in DAYS} for p in staff}

    for d, arr in plan.items():
        for b in arr:
            by[b.person_id][d] += hours_between(b.start, b.end)

    rows = []
    for p in staff:
        total = sum(by[p.id][d] for d in DAYS)
        rows.append({
            "Personne": id2name[p.id],
            **{d: _fmt(by[p.id][d]) for d in DAYS},
            "Total": _fmt(total),
            "Objectif": target[p.id],
            "Écart (±h)": round(total - target[p.id], 2)  # + = heures sup, - = heures retirées
        })
    cols = ["Personne"] + DAYS + ["Total", "Objectif", "Écart (±h)"]
    return pd.DataFrame(rows)[cols]

# -------- util interne --------
def _fmt(hours: float) -> str:
    """h:mm arrondi au 5 min."""
    mins = int(round(hours * 60 / 5) * 5)
    h, m = divmod(mins, 60)
    return f"{h}h{m:02d}"

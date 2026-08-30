# visuals.py
import pandas as pd
import plotly.express as px
from datetime import datetime, date, timedelta
from typing import Dict, List
from models import DAYS, Person, ShiftBlock
from timeutils import hhmm, duration_h, format_hdur

def _week_dates():
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return [monday + timedelta(days=i) for i in range(7)]

def figure_week_timeline(plan: Dict[str, List[ShiftBlock]], staff: List[Person]):
    """Timeline hebdo claire + custom_data pour édition par clic."""
    id2name = {p.id: p.name for p in staff}
    days = _week_dates()
    rows=[]
    for i, d in enumerate(DAYS):
        base = days[i]
        for b in plan[d]:
            rows.append({
                "jour": d,
                "pid": b.person_id,
                "nom": id2name.get(b.person_id, f"ID {b.person_id}"),
                "start_str": hhmm(b.start),
                "end_str":   hhmm(b.end),
                "Début": datetime.combine(base, b.start),
                "Fin":   datetime.combine(base, b.end)
            })
    if not rows:
        return px.scatter(title="Semaine (vide)")
    df = pd.DataFrame(rows)
    fig = px.timeline(
        df, x_start="Début", x_end="Fin", y="nom", color="jour",
        custom_data=["jour","pid","nom","start_str","end_str"],
        title="Timeline — semaine complète"
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_traces(
        hovertemplate="%{customdata[2]} — %{customdata[0]} %{customdata[3]}→%{customdata[4]}",
        text=None
    )
    fig.update_layout(
        height=480, margin=dict(l=0,r=0,t=40,b=0),
        xaxis=dict(showgrid=True, dtick=24*60*60*1000, tickformat="%a %d %b"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0)
    )
    return fig

def figure_day_timeline(day: str, plan: Dict[str, List[ShiftBlock]], staff: List[Person]):
    id2name = {p.id: p.name for p in staff}
    base = date.today()
    rows=[]
    for b in plan[day]:
        rows.append({"Personne": id2name.get(b.person_id, f"ID {b.person_id}"),
                     "Début": datetime.combine(base, b.start),
                     "Fin":   datetime.combine(base, b.end)})
    if not rows:
        return px.scatter(title=f"{day} (vide)")
    df = pd.DataFrame(rows)
    fig = px.timeline(df, x_start="Début", x_end="Fin", y="Personne", color="Personne", title=f"Timeline — {day}")
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(height=320, margin=dict(l=0,r=0,t=40,b=0), showlegend=False)
    return fig

def df_periods_for_day(day: str, plan: Dict[str, List[ShiftBlock]], staff: List[Person]) -> pd.DataFrame:
    id2name = {p.id: p.name for p in staff}
    rows=[{"Personne": id2name.get(b.person_id, f"ID {b.person_id}"),
           "Début": hhmm(b.start), "Fin": hhmm(b.end),
           "Durée": format_hdur(duration_h(b.start,b.end))}
           for b in sorted(plan[day], key=lambda x:(x.person_id,x.start))]
    return pd.DataFrame(rows)

def df_week_for_person(pid: int, plan: Dict[str, List[ShiftBlock]], staff: List[Person]) -> pd.DataFrame:
    name = next((p.name for p in staff if p.id==pid), f"ID {pid}")
    rows=[]
    total_week = 0.0
    for d in DAYS:
        blocks = [b for b in plan[d] if b.person_id==pid]
        if not blocks:
            rows.append({"Jour": d, "Périodes": "-", "Total jour": format_hdur(0.0)})
        else:
            periods = ", ".join([f"{hhmm(b.start)}–{hhmm(b.end)}" for b in blocks])
            total = sum(duration_h(b.start,b.end) for b in blocks)
            total_week += total
            rows.append({"Jour": d, "Périodes": periods, "Total jour": format_hdur(total)})
    df = pd.DataFrame(rows)
    df.loc[len(df.index)] = {"Jour": "TOTAL", "Périodes": "", "Total jour": format_hdur(total_week)}
    return df

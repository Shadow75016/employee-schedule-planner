# canvas_utils.py
from typing import Dict, List, Tuple, Optional
from PIL import Image, ImageDraw, ImageFont
from models import DAYS, ShiftBlock, DayOpen, Person
from timeutils import hhmm, parse_hhmm, hours_between, add_minutes, clamp
import math

# Palette simple et stable
PALETTE = [
    "#1f77b4","#ff7f0e","#2ca02c","#d62728","#9467bd",
    "#8c564b","#e377c2","#7f7f7f","#bcbd22","#17becf",
    "#4c78a8","#f58518","#54a24b","#e45756","#72b7b2",
    "#f2cf5b","#b279a2","#ff9da6","#9c755f","#bab0ab"
]
def id_to_color(pid: int) -> str:
    return PALETTE[(pid-1) % len(PALETTE)]

def _time_range(openings: Dict[str, DayOpen]) -> Tuple[str,str]:
    """plage globale (min début, max fin) en HH:MM, pour l'axe X."""
    starts = [v.start for v in openings.values() if v.open and v.start]
    ends   = [v.end   for v in openings.values() if v.open and v.end]
    if not starts or not ends:
        return "09:00","17:00"
    mn = min(starts); mx = max(ends)
    return hhmm(mn), hhmm(mx)

def build_week_background(openings: Dict[str, DayOpen], width=1200, row_h=90):
    """Image PIL avec jours à gauche et heures en bas."""
    left_margin = 100
    right_margin = 40
    bottom = 50
    top = 30
    h = row_h*7 + top + bottom
    w = width + left_margin + right_margin

    img = Image.new("RGB", (w, h), "white")
    drw = ImageDraw.Draw(img)
    # police
    try:
        font = ImageFont.truetype("arial.ttf", 14)
        font_b = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default(); font_b = font

    # x range
    tmin_s, tmax_s = _time_range(openings)
    # repère minutes
    from datetime import datetime
    tmin = datetime.strptime(tmin_s, "%H:%M")
    tmax = datetime.strptime(tmax_s, "%H:%M")
    total_min = int((tmax - tmin).seconds / 60)

    # grille horizontale + labels jours
    for i, d in enumerate(DAYS):
        y = top + i*row_h
        # ligne du jour
        drw.line([(left_margin, y), (w-right_margin, y)], fill="#e5e5e5", width=1)
        # label
        drw.text((10, y + row_h/2 - 8), d, fill="black", font=font_b)
    drw.line([(left_margin, top+7*row_h), (w-right_margin, top+7*row_h)], fill="#e5e5e5", width=1)

    # grille verticale heures
    x0 = left_margin; x1 = w - right_margin
    for H in range(0, total_min+1, 60):
        x = x0 + (H/total_min)*(x1-x0)
        drw.line([(x, top), (x, top+7*row_h)], fill="#f0f0f0", width=1)
        # label en bas
        hours = (tmin.hour + H//60) % 24
        drw.text((x-12, h-bottom+8), f"{hours:02d}:00", fill="black", font=font)

    meta = {
        "left": left_margin, "right": right_margin, "top": top, "bottom": bottom,
        "width": width, "row_h": row_h,
        "tmin": tmin_s, "tmax": tmax_s, "total_min": total_min
    }
    return img, meta

def _time_to_x(t_str: str, meta) -> float:
    from datetime import datetime
    tmin = datetime.strptime(meta["tmin"], "%H:%M")
    t = datetime.strptime(t_str, "%H:%M")
    minutes = int((t - tmin).seconds/60)
    x = meta["left"] + (minutes/meta["total_min"]) * meta["width"]
    return x

def _x_to_time(x: float, meta) -> str:
    tmin_h, tmin_m = map(int, meta["tmin"].split(":"))
    minutes = (x - meta["left"]) / meta["width"] * meta["total_min"]
    minutes = int(round(minutes/5)*5)
    tot = tmin_h*60 + tmin_m + minutes
    h = (tot//60) % 24; m = tot % 60
    return f"{h:02d}:{m:02d}"

def schedule_to_fabric(plan: Dict[str, List[ShiftBlock]], staff: List[Person], openings: Dict[str, DayOpen], width=1200, row_h=90):
    """Transforme le planning en objets Fabric.js pour le canvas."""
    bg, meta = build_week_background(openings, width, row_h)  # pour les bornes X
    objects=[]
    name_by_id={p.id:p.name for p in staff}
    for i, d in enumerate(DAYS):
        for b in plan.get(d, []):
            if not (openings[d].open): continue
            x1 = _time_to_x(hhmm(b.start), meta)
            x2 = _time_to_x(hhmm(b.end), meta)
            y  = meta["top"] + i*row_h + 8
            obj = {
                "type":"rect","left": x1, "top": y, "width": max(10.0, x2-x1), "height": row_h-16,
                "fill": id_to_color(b.person_id), "stroke": "#222", "strokeWidth": 1,
                "name": str(b.person_id), "hasControls": True, "hasBorders": True, "opacity": 0.75
            }
            # petite étiquette
            label = {
                "type":"textbox","left": x1+4,"top": y+4,"width": max(10.0,x2-x1-8),"height":16,
                "text": f"{name_by_id.get(b.person_id,'?')}  {hhmm(b.start)}–{hhmm(b.end)}",
                "fontSize": 12, "editable": False, "backgroundColor":"rgba(255,255,255,0.6)"
            }
            objects.append(obj); objects.append(label)
    return {"objects": objects, "background":"white"}

def fabric_to_schedule(json_data, openings: Dict[str, DayOpen], staff: List[Person], width=1200, row_h=90):
    """Lit les rectangles du canvas et recompose le planning."""
    if not json_data or "objects" not in json_data: 
        return None
    # retrouver meta
    bg, meta = build_week_background(openings, width, row_h)
    # ne garder que les rectangles (on ignore les textbox)
    rects = [o for o in json_data["objects"] if o.get("type")=="rect"]
    out = {d: [] for d in DAYS}
    for r in rects:
        left = float(r.get("left",0.0)); top = float(r.get("top",0.0)); width_px = float(r.get("width",0.0))
        pid = int(r.get("name","0")) if str(r.get("name","0")).isdigit() else None
        if not pid: continue
        # jour par ligne
        row_index = int((top - meta["top"]) // row_h)
        if row_index < 0 or row_index > 6: continue
        day = DAYS[row_index]
        if not openings[day].open: continue
        # bornes
        start = _x_to_time(left, meta)
        end   = _x_to_time(left + width_px, meta)
        # clamp dans la fenêtre d'ouverture du jour
        s = parse_hhmm(start); e = parse_hhmm(end)
        s = clamp(openings[day].start, openings[day].end, s)
        if e < s: e = openings[day].end
        e = clamp(openings[day].start, openings[day].end, e)
        out[day].append(ShiftBlock(pid, s, e))
    # fusion par personne si contigu
    for d in DAYS:
        arr = sorted(out[d], key=lambda x:(x.person_id, x.start, x.end))
        merged=[]
        for b in arr:
            if merged and merged[-1].person_id==b.person_id and merged[-1].end==b.start:
                merged[-1] = ShiftBlock(b.person_id, merged[-1].start, b.end)
            else:
                merged.append(b)
        out[d] = merged
    return out

# app.py
import streamlit as st
import pandas as pd

from models import DAYS, Person, DayOpen, Rules, ShiftBlock
from storage import (
    load_staff, save_staff,
    load_openings, save_openings,
    load_rules, save_rules,
    load_schedule, save_schedule,
)
from scheduler import generate_schedule, compute_hours_table, weekly_open_hours
from canvas_utils import build_week_background, schedule_to_fabric, fabric_to_schedule, id_to_color
from timeutils import hhmm, parse_hhmm, format_hdur

from streamlit_drawable_canvas import st_canvas

st.set_page_config(page_title="Planificateur — Hebdo éditable", layout="wide")

# --------- ÉTAT ---------
if "init" not in st.session_state:
    st.session_state.staff = load_staff()
    st.session_state.next_id = max([p.id for p in st.session_state.staff], default=0) + 1
    st.session_state.openings = load_openings()
    st.session_state.rules = load_rules()
    st.session_state.schedule = load_schedule()
    st.session_state.init = True

staff     = st.session_state.staff
openings  = st.session_state.openings
rules     = st.session_state.rules
schedule  = st.session_state.schedule

# --------- SIDEBAR ---------
st.sidebar.title("⚙️ Paramètres")

with st.sidebar.expander("Horaires d'ouverture", True):
    for d in DAYS:
        row = openings[d]
        opened = st.checkbox(f"{d} ouvert", value=row.open, key=f"open_{d}")
        if opened:
            c1, c2 = st.columns(2)
            d1 = c1.text_input(f"Début {d}", value=hhmm(row.start) or "09:00", key=f"d_{d}")
            d2 = c2.text_input(f"Fin {d}",   value=hhmm(row.end) or "17:00", key=f"f_{d}")
            try:
                t1, t2 = parse_hhmm(d1), parse_hhmm(d2)
                if t2 <= t1:
                    st.warning(f"{d}: fin après début.")
                else:
                    row.open, row.start, row.end = True, t1, t2
            except Exception:
                st.warning(f"{d}: format HH:MM invalide")
        else:
            row.open, row.start, row.end = False, None, None

with st.sidebar.expander("Règles & génération initiale", False):
    c1, c2 = st.columns(2)
    rules.target_staffing = c1.number_input("Effectif cible simultané", 2, 20, rules.target_staffing)
    rules.staff_tolerance = c2.number_input("Tolérance (±)", 0, 3, rules.staff_tolerance)
    c3, c4 = st.columns(2)
    rules.min_shift_hours = c3.number_input("Durée min d'un poste (h)", 2.0, 8.0, rules.min_shift_hours, 0.5)
    rules.max_shift_hours = c4.number_input("Durée max d'un poste (h)", 4.0, 10.0, rules.max_shift_hours, 0.5)
    st.caption("La génération respecte : effectif ~ constant, ≥ 2 en ouverture/fermeture, ≥ 3 personnes différentes par jour.")

with st.sidebar.expander("💾 Sauvegarde / Export", False):
    if st.button("Sauvegarder"):
        save_staff(staff); save_openings(openings); save_rules(rules); save_schedule(schedule)
        st.success("Données enregistrées.")
    if st.button("Exporter (CSV)"):
        rows=[]
        for j, arr in schedule.items():
            for b in arr:
                name = next((p.name for p in staff if p.id==b.person_id), f"ID {b.person_id}")
                rows.append({"jour": j, "personne": name, "debut": hhmm(b.start), "fin": hhmm(b.end)})
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.download_button("Télécharger CSV", df.to_csv(index=False).encode("utf-8"), "planning.csv", "text/csv")

# --------- PAGE ---------
st.title("🗓️ Planning hebdomadaire — visuel éditable")

# 1) Équipe
st.header("1) Équipe")
def day_checks(default, keypref):
    cols = st.columns(7)
    out=[]
    for i,d in enumerate(DAYS):
        if cols[i].checkbox(d, value=(d in default), key=f"{keypref}_{d}"): out.append(d)
    return out

with st.form("add_staff"):
    c1,c2 = st.columns([2,1])
    name = c1.text_input("Nom")
    weekly = c2.number_input("Heures cibles / semaine", 0, 60, 35)
    st.caption("Jours préférés :")
    pref = day_checks(["Lundi","Mardi","Mercredi","Jeudi","Vendredi"], "add")
    if st.form_submit_button("Ajouter"):
        if not name.strip(): st.error("Nom requis.")
        elif not pref: st.error("Sélectionne au moins un jour.")
        else:
            pid = st.session_state.next_id; st.session_state.next_id += 1
            staff.append(Person(pid, name.strip(), int(weekly), pref))
            st.success(f"{name} ajouté(e) — ID {pid}")

if staff:
    df_staff = pd.DataFrame([p.to_dict() for p in staff])
    st.dataframe(df_staff, use_container_width=True, height=220)

    st.markdown("**Modifier une personne**")
    ids=[p.id for p in staff]
    if ids:
        sel = st.selectbox("ID", ids)
        p = next(x for x in staff if x.id==sel)
        c1,c2 = st.columns([2,1])
        p.name = c1.text_input("Nom", value=p.name, key=f"nm_{sel}") or p.name
        p.weekly_hours = int(c2.number_input("Heures cibles / semaine", 0, 60, p.weekly_hours, key=f"wh_{sel}"))
        st.caption("Jours préférés :")
        newpref = day_checks(p.preferred_days, f"pref_{sel}")
        if newpref: p.preferred_days = newpref

    st.write("")
    cdel1, cdel2 = st.columns([1,3])
    to_del = cdel1.number_input("Supprimer (ID)", 0, value=0, step=1)
    if cdel2.button("Supprimer"):
        before=len(staff); staff[:] = [x for x in staff if x.id != int(to_del)]
        st.success("Supprimé.") if len(staff)<before else st.warning("ID introuvable.")

# 2) Génération initiale (sans pauses, effectif quasi constant)
st.header("2) Génération automatique")
if st.button("⚡ Générer un planning"):
    schedule = generate_schedule(staff, openings, rules)
    st.session_state.schedule = schedule
    st.success("Planning généré.")

# 3) Visuel hebdo — ÉDITION DIRECTE (drag/resize)
st.header("3) Planning de la semaine (éditable)")
OPEN_HOURS = weekly_open_hours(openings)
st.caption(f"Heures d'ouverture cumulées sur la semaine : **{format_hdur(OPEN_HOURS)}**")

# fond + objets
W, ROW_H = 1200, 90
bg_img, x_meta = build_week_background(openings, width=W, row_h=ROW_H)
fabric = schedule_to_fabric(schedule, staff, openings, width=W, row_h=ROW_H)

st.info("• Mode **Déplacer/Redimensionner** : transform\n"
        "• Mode **Ajouter un bloc** : rectangle\n"
        "• Les couleurs = personnes (légende à droite).")

col_canv, col_legend = st.columns([3,1], vertical_alignment="top")

with col_canv:
    mode = st.radio("Mode édition", ["Déplacer/Redimensionner", "Ajouter un bloc"], horizontal=True)
    drawing_mode = "transform" if mode=="Déplacer/Redimensionner" else "rect"

    # couleur du nouveau bloc (si ajout)
    sel_person = None
    if drawing_mode == "rect" and staff:
        sel_name = st.selectbox("Personne à ajouter", [p.name for p in staff], key="who_add")
        sel_person = next(p for p in staff if p.name==sel_name)
        fill_color = id_to_color(sel_person.id)
    else:
        fill_color = "#3388ff"

    canvas_state = st_canvas(
        background_image=bg_img,
        height=ROW_H*7+80, width=W+140, drawing_mode=drawing_mode,
        stroke_width=1, stroke_color="#111111", fill_color=fill_color, background_color="#ffffff",
        initial_drawing=fabric, key="week_canvas", update_streamlit=True
    )

    # Appliquer les changements du canvas → planning
    if st.button("💾 Appliquer les changements du graphique"):
        new_sched = fabric_to_schedule(canvas_state.json_data, openings, staff, width=W, row_h=ROW_H)
        if new_sched is not None:
            st.session_state.schedule = new_sched
            st.success("Planning mis à jour depuis le graphique.")
        else:
            st.error("Impossible de lire les données du canvas.")

with col_legend:
    st.markdown("### Légende")
    for p in staff:
        st.markdown(f"<div style='display:flex;align-items:center;margin:4px 0'>"
                    f"<div style='width:16px;height:16px;background:{id_to_color(p.id)};margin-right:8px;border:1px solid #222'></div>"
                    f"{p.name}</div>", unsafe_allow_html=True)

# 4) Tableaux (jour + hebdo par personne + récap avec écarts)
st.header("4) Tableaux")

day_sel = st.selectbox("Jour", DAYS, index=0)
rows=[]
for b in sorted(schedule.get(day_sel, []), key=lambda x:(x.start,x.end,x.person_id)):
    name = next((p.name for p in staff if p.id==b.person_id), f"ID {b.person_id}")
    rows.append({"Personne": name, "Début": hhmm(b.start), "Fin": hhmm(b.end)})
st.dataframe(pd.DataFrame(rows), use_container_width=True, height=260)

st.subheader("Heures hebdomadaires — par personne (inclut tes modifications)")
st.dataframe(compute_hours_table(schedule, staff), use_container_width=True, height=360)

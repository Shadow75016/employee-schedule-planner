## Mémo – Projet Planificateur (Python / Streamlit)



#### bibliothèque logicielle



* Python + Streamlit : interface web
* Pandas : tableaux de récap
* streamlit-drawable-canvas + Pillow (PIL) : planning hebdo éditable (glisser/étirer) avec fond “jours à gauche / heures en bas”
* JSON : persistance (fichiers dans data/)



#### Fichiers et rôles



* app.py : UI principale, formulaires (ouvertures/équipe/réglages), génération, édition sur le graphique, export CSV, récap heures
* models.py : modèles (Person, DayOpen, Rules, ShiftBlock)
* timeutils.py : outils HH:MM (parse\_hhmm, hhmm, add\_minutes, hours\_between, format\_hdur)
* storage.py : sauvegarde/chargement JSON (staff, openings, rules, schedule)



scheduler.py : génération initiale réaliste (effectif quasi constant), total d’ouverture semaine, tableau d’heures

* generate\_schedule(staff, openings, rules)
* weekly\_open\_hours(openings)
* compute\_hours\_table(plan, staff)



canvas\_utils.py : rendu et aller/retour graphique ↔ planning

* build\_week\_background(openings, width, row\_h)
* schedule\_to\_fabric(plan, staff, openings, …)
* fabric\_to\_schedule(json\_data, openings, staff, …)
* id\_to\_color(pid)



#### Fonctionnement (flux)



* Définir les heures d’ouverture par jour et l’équipe (nom, heures/semaine, jours préférés)
* Régler l’effectif cible et les durées min/max d’un poste
* Générer le planning (effectif constant ± tolérance, ≥2 personnes à l’ouverture/fermeture, au moins 3 personnes différentes/jour quand possible)
* Éditer directement sur le graphique semaine (déplacer/allonger/raccourcir/ajouter), puis “Appliquer”
* Pas de pauses automatiques : on les ajoute manuellement comme blocs
* Voir l’indicateur “heures d’ouverture hebdo” et le récap des heures (Total, Objectif, Écart ±h); les écarts reflètent les modifications manuelles



#### Paramètres clés (Rules)



* target\_staffing : nombre de personnes simultanées visé
* staff\_tolerance : écart autorisé (±) autour de l’effectif visé
* min\_shift\_hours / max\_shift\_hours : durée min/max d’un poste



#### Données stockées (dossier data/)



* staff.json, openings.json, rules.json, schedule.json



#### Commandes utiles



* Installation : pip install streamlit pandas plotly streamlit-drawable-canvas pillow
* Lancement : streamlit run app.py

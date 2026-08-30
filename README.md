# Planificateur

## Présentation

Planificateur est une application de planification développée en Python. Elle regroupe les éléments nécessaires à la préparation et à l’organisation d’un planning à partir de données et de règles conservées dans des fichiers JSON.

Le projet est structuré autour d’un point d’entrée applicatif, de modules Python dédiés au modèle, à la planification, au stockage, à la gestion du temps et aux éléments visuels, ainsi que d’un répertoire de données de référence.

## Objectif du projet

L’objectif est de fournir une base claire pour :

- organiser des besoins de planification ;
- prendre en compte des ouvertures et des règles ;
- gérer les informations relatives au personnel ;
- produire et présenter un planning ;
- centraliser les fonctions liées au temps, au stockage et à l’affichage.

Les détails du comportement métier dépendent des règles et des données effectivement configurées dans le projet.

## Organisation du projet

Le projet sépare :

- la logique applicative (`app.py`) ;
- les fonctions liées au canevas et aux éléments visuels (`canvas_utils.py`, `visuals.py`) ;
- les modèles de données (`models.py`) ;
- la logique de planification (`scheduler.py`) ;
- la persistance ou la gestion du stockage (`storage.py`) ;
- les utilitaires de temps (`timeutils.py`) ;
- les données de configuration et de référence dans `data/`.

Cette description reste volontairement générale afin de ne pas présumer de fonctionnalités qui ne seraient pas documentées dans le code ou les fichiers de configuration.

## Données

Le répertoire `data/` contient quatre fichiers JSON :

- `besoins.json` : données relatives aux besoins de planification ;
- `ouvertures.json` : informations relatives aux périodes ou créneaux d’ouverture ;
- `rules.json` : règles utilisées par l’application ;
- `staff.json` : informations relatives au personnel.

Le contenu de ces fichiers constitue la source de configuration du projet. Il convient de conserver une structure JSON compatible avec les attentes du code lors de toute modification.

## Outils utilisés

- **Python**
- **JSON** pour les données de configuration

Aucun fichier de dépendances n’étant présent dans l’arborescence fournie, les bibliothèques externes éventuellement nécessaires ne peuvent pas être déduites de ce seul inventaire.

## Structure du projet

```text
planificateur/
├── app.py
├── canvas_utils.py
├── models.py
├── scheduler.py
├── storage.py
├── timeutils.py
├── visuals.py
├── README.md
├── recap projet planificateur.md
└── data/
    ├── besoins.json
    ├── ouvertures.json
    ├── rules.json
    └── staff.json
```

> `__pycache__/` peut apparaître après l’exécution de Python. Il s’agit d’un répertoire généré automatiquement, et non d’un fichier source du projet ; il est donc exclu de la structure ci-dessus.

## Lancer le projet

Depuis le répertoire racine du projet, le fichier `app.py` constitue le point d’entrée apparent :

```bash
python app.py
```

Cette commande suppose que Python est installé et que l’environnement d’exécution dispose des éventuelles dépendances requises par le code. Comme aucun fichier `requirements.txt` ou équivalent ne figure dans l’arborescence fournie, l’installation des dépendances doit être vérifiée directement dans les imports et la documentation du projet avant exécution.

## Points d’attention

- Vérifier la validité et la structure des fichiers JSON avant de modifier les données.
- Conserver les noms de fichiers attendus par l’application.
- Ne pas versionner les artefacts générés tels que `__pycache__/`.
- Adapter la commande de lancement si le code ou la documentation interne indique un autre mode d’exécution.

## Limites de la documentation

Ce README décrit l’organisation générale du projet à partir de son arborescence. Il ne prétend pas détailler des fonctionnalités, des règles de calcul ou une interface qui ne seraient pas explicitement établies par les fichiers du projet.

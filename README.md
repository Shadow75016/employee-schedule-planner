# Card Games Streamlit

Application web développée avec Python et Streamlit regroupant plusieurs jeux de cartes. Elle propose une interface interactive, une gestion de l’état des parties, un système de règles, un suivi des victoires et défaites ainsi qu’une sauvegarde des statistiques avec SQLite.

## Présentation

Ce projet consiste à créer une application de jeux de cartes accessible depuis une interface web interactive. L’utilisateur peut sélectionner un jeu, lancer une partie et suivre son évolution directement depuis l’application.

L’application gère les actions des joueurs, applique les règles propres à chaque jeu et enregistre les résultats afin de conserver un historique des performances.

## Objectifs

- Regrouper plusieurs jeux de cartes dans une seule application
- Proposer une interface interactive et facile à utiliser
- Gérer automatiquement le déroulement des parties
- Appliquer les règles propres à chaque jeu
- Suivre les victoires et les défaites
- Sauvegarder les statistiques des parties
- Utiliser SQLite pour stocker les résultats

## Fonctionnalités

- Sélection d’un jeu de cartes
- Lancement d’une nouvelle partie
- Gestion de l’état de la partie
- Application des règles de jeu
- Suivi des scores
- Comptabilisation des victoires et des défaites
- Sauvegarde des statistiques
- Stockage des données dans une base SQLite

## Outils utilisés

- Python
- Streamlit
- SQLite
- Git et GitHub

## Fonctionnement

L’utilisateur sélectionne un jeu parmi ceux proposés dans l’application. Il peut ensuite démarrer une partie et effectuer les différentes actions disponibles.

L’application gère automatiquement l’évolution de la partie, vérifie les règles du jeu et détermine le résultat final. Les statistiques sont ensuite mises à jour et sauvegardées dans une base de données SQLite.

## Données enregistrées

Les informations suivantes peuvent être sauvegardées :

- le nom du jeu
- le résultat de la partie
- le nombre de victoires
- le nombre de défaites
- les scores des joueurs
- la date de la partie

## Installation

Installer les dépendances du projet :

pip install -r requirements.txt

## Lancement de l’application

Depuis la racine du projet, exécuter la commande suivante :

streamlit run app.py

L’application sera ensuite accessible depuis un navigateur web.

## Structure du projet

card-games-streamlit/
├── app.py
├── games/
│   ├── __init__.py
│   └── ...
├── database/
│   └── ...
├── assets/
│   └── ...
├── requirements.txt
├── .gitignore
└── README.md

## Limites du projet

- Le nombre de jeux disponibles dépend de l’avancement du projet.
- L’application repose sur une interface Streamlit unique.
- Les statistiques sont stockées localement dans une base SQLite.
- Le projet ne prévoit pas nécessairement de système de comptes utilisateurs.

## Améliorations possibles

- Ajouter de nouveaux jeux de cartes
- Ajouter un mode multijoueur
- Ajouter plusieurs niveaux de difficulté
- Améliorer l’interface graphique
- Ajouter un classement général
- Ajouter des graphiques statistiques
- Permettre de sauvegarder et reprendre une partie
- Déployer l’application en ligne

## Objectif du projet

Ce projet a pour objectif de mettre en pratique le développement d’une application interactive avec Python et Streamlit, tout en utilisant SQLite pour gérer et conserver les statistiques des parties.

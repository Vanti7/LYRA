# LYRA

Bienvenue sur la page GitHub de LYRA, le gestionnaire de budget intelligent codé par un dev qui ne sait pas gerer le sien

Lyra est une application Python avec interface graphique QML/PyQt6
Elle permet d'ajouter salaire et charges, puis calcule le reste à allouer selon des modèles de gestion communs.

---

## Fonctionnalités actuelles

- Saisie du salaire et des charges
- Sauvegarde automatique des données dans `data.json`
- Interface graphique moderne grâce à PyQt6 + QML

---

## Installation

1. Clone le dépôt :
```bash
git clone https://github.com/vanti7/lyra.git
cd lyre
```

2. Crée un environnement virtuel et active-le (Windows) :
```bash
python -m venv venv
venv\Scripts\activate
```

3. Installe les dépendances :
```bash
pip install -r requirements.txt
```
4. Lance l'application
```bash
pyhton main.py
```
---

## Structure du projet

* main.py : point d'entrée de l'application

* backend.py : gestion des données et logique métier

* ui/ : fichiers QML pour l'interface
    *main.qml

* data.json : stockage local des données utilisateur

---

## Contributions

Le projet est propriétaire.
Pour toute modification, utilise les branches dédiées et soumets les modifications via pull requests internes.

Seul les developpeurs du projet LYRA sont autorisé a consulter et a modifier le code du projet.

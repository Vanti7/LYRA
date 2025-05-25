##CHANGELOG

###v0.1.0 — Initialisation du projet

Ajouté

- Saisie salaire et charges (master)

- Sauvegarde locale dans data.json (master)

- Interface graphique minimaliste avec QML/PyQt6 (master)

##v0.2.0 — Saisie multiple de revenus et dépenses

Ajouté

- Ajout de plusieurs lignes de revenus et dépenses avec libellés explicites (feature/multi_income_expenses)

- Boutons dynamiques d’ajout et de suppression, dialogues de confirmation

- Calcul automatique des totaux et du solde

##v0.3.0 — Migration vers SQLite et cache mémoire

Ajouté

- Migration de la persistance de data.json vers SQLite (feature/sqlite)

- Cache mémoire pour limiter les accès disque

- Ajout de la colonne updated_at pour traquer la dernière modification

- Exposition des méthodes CRUD via PyQt6 et synchronisation QML

## V.0.4.0

Refonte de l'architecture pour permettre l'ajout efficace de features 

## V.0.4.1

- Correction des erreurs QML liées à l’utilisation de `onClicked` hors des composants appropriés
- Sécurisation des interactions utilisateur dans les listes (sélection, suppression)
- Nettoyage du code QML pour garantir le chargement sans erreur
## CHANGELOG

## v0.1.0 — Initialisation du projet

Ajouté

- Saisie salaire et charges (master)

- Sauvegarde locale dans data.json (master)

- Interface graphique minimaliste avec QML/PyQt6 (master)

## v0.2.0 — Saisie multiple de revenus et dépenses

Ajouté

- Ajout de plusieurs lignes de revenus et dépenses avec libellés explicites (feature/multi_income_expenses)

- Boutons dynamiques d’ajout et de suppression, dialogues de confirmation

- Calcul automatique des totaux et du solde

## v0.3.0 — Migration vers SQLite et cache mémoire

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

## V.0.5.0

- Ajout de la gestion des catégories (table dédiée, modèle QML, CRUD)
- Sélection de la catégorie lors de la saisie d’un revenu ou d’une dépense
- Catégories par défaut ajoutées automatiquement à l’initialisation

## V.0.5.1

- Intégration complète du modèle de dépenses (affichage, ajout, synchronisation QML)
- Ajout du formulaire QML pour la saisie des dépenses avec sélection de catégorie

## V.0.5.2

- Intégration complète du modèle de revenus (affichage, ajout, synchronisation QML)
- Ajout du formulaire QML pour la saisie des revenus avec sélection de catégorie

## V.0.5.3

- Ajout des fonctions de suppression et modification de catégorie (backend)

## V.0.5.4

- Ajout d'une interface QML pour la gestion des catégories (ajout, modification, suppression)
- Synchronisation en temps réel des catégories entre l'interface et la base de données
- Amélioration de l'expérience utilisateur pour la gestion des catégories

## V.0.5.5

Correctif & améliorations

- Correction de l'exposition de la méthode `refresh()` du modèle de catégories pour la rendre accessible depuis QML
- Correction des propriétés dynamiques dans `CategoryManager.qml` pour permettre le passage du modèle en propriété
- Correction des boucles infinies lors de l'édition des catégories (utilisation de propriétés locales dans les delegates)
- Séparation claire de la gestion des catégories dans un onglet dédié
- Amélioration de la robustesse de la synchronisation QML/Python pour les catégories

## V.0.5.6

Refonte de l'interface de gestion des catégories

- Simplification de l'interface avec un affichage en deux colonnes (dépenses/revenus)
- Unification du formulaire d'ajout avec un sélecteur de type
- Optimisation des performances avec l'utilisation de Layout et ScrollView
- Implémentation des fonctionnalités d'ajout et de suppression des catégories
- Amélioration de la robustesse du modèle de données avec gestion des erreurs
# Lyra - Liste des fonctionnalités

Ce document liste les fonctionnalités prévues pour Lyra, leur état actuel, et les branches associées.

---

## Fonctionnalités déjà implémentées

| Fonctionnalité                    | Description                                                           | Branche                                   | Statut        |
|-----------------------------------|------------------------------------------------                       |------------------                         |-------------- |
| Saisie salaire et charges         | Permet de saisir salaire et charges                                   | master                                    | ✅ Terminé    |
| Sauvegarde des données            | Sauvegarde locale dans `data.json`                                    | master                                    | ✅ Terminé    |
| Interface graphique QML/PyQt6     | Interface minimaliste moderne                                         | master                                    | ✅ Terminé    |
| Saisie revenus et dépenses        | Permet d'ajouter plusieurs lignes de revenus et dépenses avec libellés| feature/multi_income_expenses -> master   | ✅ Terminé    |
| Migration json vers sqlite        | La persistance des data a été migré vers une base sqlite              | feature/sqlite -> master                  | ✅ Terminé    |
| Gestion des catégories de dépenses| Permet de classer et visualiser les dépenses par catégorie, interface QML complète (CRUD) | feature/categories | ✅ Terminé    |
| Infographie budget                | Graphiques (camembert, histogrammes) pour visualiser la répartition du budget | feature/charts   | ✅ Terminé    |
| Gestion de l'épargne             | Suivi de l'épargne avec objectifs, dépôts et retraits                | feature/savings   | ✅ Terminé    |

---

## Fonctionnalités à implémenter

| Fonctionnalité                      | Description                                    | Branche          | Statut        |
|-----------------------------------|------------------------------------------------|------------------|---------------|
| Suggestions IA                    | Suggestions intelligentes d'allocation budgétaire via IA | feature/ia_suggestions | À faire  |
| Export des données                | Export CSV/Excel des données de budget          | À définir        | À faire       |
| Authentification utilisateur      | Ajout d'un système de comptes utilisateurs sécurisés | À définir        | À faire       |

---

## Notes

- Chaque fonctionnalité majeure aura sa propre branche dédiée.
- Le README sera mis à jour en fonction de l'état d'avancement de ces fonctionnalités.
- Propositions et idées supplémentaires peuvent être ajoutées ci-dessous.

---

## Idées futures

- Synchronisation avec des comptes bancaires (API)
- Gestion multi-devises
- Notifications et rappels personnalisés




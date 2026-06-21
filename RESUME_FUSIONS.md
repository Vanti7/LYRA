# 📋 Résumé des fusions / état des intégrations

**Date** : 2026-06-21

> ⚠️ Ancienne version corrigée : elle affirmait que le chiffrement E2EE et la
> sync avaient été fusionnés dans le trunk. **Ce n'est pas le cas.** Ces modules
> restent isolés sur `origin/feature/secure-sync` et ne sont branchés à aucune
> partie de l'application.

---

## ✅ Réellement intégré dans le trunk (`feature/ia_suggestions`)

- Migration JSON → SQLite + cache mémoire
- Saisie multiple revenus / dépenses
- Gestion des catégories (CRUD, séparation revenu/dépense)
- Graphiques (camembert dépenses, évolution revenus/dépenses, solde)
- Gestion de l'épargne (dépôts/retraits, objectif, progression)
- WIP : analyse des dépenses (anomalies z-score, tendances par catégorie)

## 🚧 En cours — session "import Boursorama" (branche `feature/import-boursorama`)

- Importeur d'export Boursorama (XLSX/CSV, 12 colonnes, idempotent)
- Moteur de catégorisation par règles (`rules.yaml`)
- Détecteurs : récurrences, frais bancaires, découvert, pics
- Tests pytest + script de démo CLI

## ❌ NON intégré (parqué, hors scope)

- Chiffrement E2EE (`backend/security/encryption.py`) — `secure-sync` uniquement
- Sync (`backend/sync/sync_manager.py`) — `secure-sync` uniquement
- Sous-catégories (`subcategory_model.py`) — `feature/categories` uniquement
- Intégration GoCardless / Nordigen — **inexistante**

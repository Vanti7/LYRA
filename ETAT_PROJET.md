# 📊 ÉTAT DU PROJET LYRA — Audit réel

**Date d'analyse** : 2026-06-21
**Branche de travail** : `feature/import-boursorama` (issue de `feature/ia_suggestions`)

> ⚠️ Ce fichier remplace une ancienne version **factuellement fausse** qui
> décrivait une `master` en v0.9.1 avec intégration GoCardless. Après audit git,
> rien de tout cela n'existe dans le repo. Le contenu ci-dessous reflète l'état
> réel des branches.

---

## 🌿 ÉTAT RÉEL DES BRANCHES

| Branche | Contenu réel | État | Conflit master |
|---|---|---|---|
| `master` | Base SQLite + saisie revenus/dépenses (~v0.2) | **Trunk obsolète**, ancêtre de tout | base commune |
| `feature/ia_suggestions` *(local == origin)* | Catégories + charts + épargne + **WIP analyse dépenses** | **Vrai trunk de travail**, jamais mergé dans master (+17 commits) | non (en avance seulement) |
| `origin/feature/categories` | = ia_suggestions +1 commit : sous-catégories, `TransactionEditor.qml`, `qmldir` | WIP, jamais mergé | léger (quasi-superset) |
| `origin/feature/secure-sync` | E2EE (`security/encryption.py`) + `sync/sync_manager.py` + docs roadmap | WIP **parqué**, branché sur PR #8, sans la WIP analyse | divergent |

**Constats clés de l'audit :**
- ❌ **Pas d'intégration GoCardless/Nordigen** : aucun `banking/`, `BankManager.py`,
  `gocardless`, `nordigen` sur aucune branche.
- ✅ Working tree propre, **aucun stash**, `ia_suggestions` local et origin synchronisés.
- ✅ **Pas de code mort** dans la branche de travail : `backend/sync/` et
  `backend/security/` n'existent que sur `secure-sync`.
- ⚠️ `pandas` / `PyYAML` / `openpyxl` importables dans l'env mais étaient absents
  de `requirements.txt` (corrigé dans la session import Boursorama).

---

## 🗄️ SCHÉMA SQLite RÉEL

- `incomes (id, label, amount, category, updated_at)` — créée par `backend/db.py`
- `expenses (id, label, amount, category, updated_at)` — créée par `backend/db.py`
- `savings (id, amount, target_amount, description, updated_at)` — `backend/db.py`
- `categories (id, name UNIQUE, type 'revenu'|'depense')` — `backend/categories.py`
- `transactions (id, date, type 'income'|'expense', label, amount, category, created_at)`
  — créée **au runtime** par `backend/models/transaction_model.py`.
  C'est la table interrogée par `spending_analyzer.py` et la **cible de l'import**.

> Convention : les montants sont stockés **positifs** ; `type` distingue
> revenu/dépense.

### Colonnes ajoutées par l'import Boursorama (ALTER TABLE idempotents)
`merchant`, `subcategory`, `expense_type` (fixe/variable/optimisable),
`balance` (solde), `value_date`, `account`, `bank`, `import_hash` (UNIQUE,
clé d'idempotence).

---

## 📁 Structure technique (réelle, branche de travail)

```
backend/
├── BudgetManager.py            # Façade QML revenus/dépenses/épargne
├── categories.py               # CRUD catégories
├── db.py                       # Connexion + init schéma (incomes/expenses/savings)
├── analysis/
│   ├── spending_analyzer.py    # Anomalies (z-score), tendances + détecteurs import
│   └── spending_analyzer_model.py
├── importers/                  # [import de relevés, multi-banques]
│   ├── statement_importer.py   # pipeline générique (schéma, dédup, insertion)
│   └── boursorama.py           # parseur du format Boursorama
├── categorization/             # [import Boursorama]
│   ├── rules_engine.py
│   └── rules.yaml
└── models/                     # modèles QML (transaction, category, chart...)
```

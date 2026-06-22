# 🌐 LYRA — Document de conception : migration vers le web

**Date** : 2026-06-22
**Statut** : proposition à valider (aucun code engagé)
**Objectif** : faire évoluer LYRA de l'app desktop PyQt6/QML vers une **app web responsive** (« mon budget partout », mobile inclus), sans perdre les moteurs métier Python existants.

---

## 1. Décisions verrouillées

| Axe | Choix | Conséquence |
|---|---|---|
| Front | **React** en **PWA** | Responsive mobile-first, installable, offline |
| Back | **Python FastAPI** | Réutilise `backend/` (analyzer, importer, rules, encryption) |
| Données client | **IndexedDB** (local-first) | Lecture/écriture instantanées, hors-ligne |
| Serveur de données | **PostgreSQL** | Concurrence multi-utilisateur |
| Sync | Serveur de **sync push/pull** | Réconciliation entre appareils |
| Utilisateurs | **Multi-user** (moi + proches) | Auth + isolation des données par compte |
| Chiffrement | **Phasé** : pragmatique d'abord | Chiffré au repos + transit ; zéro-knowledge E2EE reporté |

> Le « rendu » recherché vient du **front React**, indépendant du langage backend.

---

## 2. Réutilisation du code existant

### ✅ Réutilisable tel quel (Python pur — le cœur de valeur)
| Module | Rôle | Surface publique |
|---|---|---|
| `backend/analysis/spending_analyzer.py` | Analyse (numpy/scipy) | `get_category_stats`, `detect_anomalies(z_threshold)`, `get_monthly_category_trends(months_back)`, `detect_recurrences(min_months, cv_threshold)`, `detect_bank_fees()`, `detect_overdraft()`, `detect_spikes(threshold, min_occurrences)` |
| `backend/importers/statement_importer.py` (+ parseurs par banque, ex. `boursorama.py`) | Import relevés XLSX/CSV, multi-formats | `import_statement(path, source, db_path, categorizer) -> {rows_read, imported, skipped_duplicates, skipped_invalid, uncategorized}` |
| `backend/categorization/rules_engine.py` + `rules.yaml` | Catégorisation regex | `RulesEngine.categorize(libelle, marchand) -> (categorie, sous_categorie, type)` |
| `backend/categories.py` | CRUD catégories/sous-catégories | `get_categories(type_)`, `add/update/delete_category`, `get_subcategories(parent)`, `add/update/delete_subcategory` |
| `backend/security/encryption.py` | AES-GCM (E2EE) | Côté serveur uniquement — **ne tourne pas dans le navigateur** |
| `backend/sync/sync_manager.py` | Protocole de sync abstrait | Base pour la phase 3 |
| `backend/banking/api/*` | GoCardless/Nordigen | Connexion bancaire |

> ⚠️ Ces modules accèdent à SQLite via `sqlite3`/`get_connection()`. Le passage à Postgres se fait en **paramétrant la couche d'accès données** (voir §5), pas en réécrivant la logique.

### ❌ À jeter / réécrire (couche Qt)
- Tous les `ui/**.qml` (15 composants) → réécrits en composants React.
- `backend/models/*.py` (les `QAbstractListModel`) → remplacés par la sérialisation Pydantic.
- Wrappers `QObject` `BudgetManager.py` / `BankManager.py` → deviennent des **services Python purs** (leur SQL est trivial à reporter).
- `backend/analysis/spending_analyzer_model.py` (wrapper Qt) → supprimé.
- `main.py` (`QQmlApplicationEngine`) → remplacé par le lanceur FastAPI.

---

## 3. Architecture cible

```
┌──────────────────────────┐        ┌──────────────────────────────┐
│  Appareil A (PWA React)  │        │   Serveur (FastAPI/Python)   │
│  ┌────────────────────┐  │  HTTPS │  ┌────────────────────────┐  │
│  │ UI React + charts  │  │◄──────►│  │ Auth multi-user (JWT)  │  │
│  ├────────────────────┤  │  REST  │  ├────────────────────────┤  │
│  │ Store IndexedDB    │  │   +    │  │ Endpoints REST         │  │
│  │ (local-first)      │  │  sync  │  │ Services Python        │  │
│  ├────────────────────┤  │        │  │  (budget/analysis/     │  │
│  │ Service worker     │  │        │  │   import/categories)   │  │
│  │ (offline + install)│  │        │  ├────────────────────────┤  │
│  └────────────────────┘  │        │  │ Couche données (repo)  │  │
└──────────────────────────┘        │  └───────────┬────────────┘  │
┌──────────────────────────┐        │              ▼               │
│  Appareil B (téléphone)  │◄──────►│        PostgreSQL            │
│  IndexedDB + SW          │  sync  │   (chiffré au repos)         │
└──────────────────────────┘        └──────────────────────────────┘
```

---

## 4. Arborescence cible

```
LYRA/
├── api/                          # NOUVEAU — application FastAPI
│   ├── main.py                   # création app, routers, CORS
│   ├── deps.py                   # dépendances (auth, session DB)
│   ├── auth/                     # inscription, login, JWT
│   ├── routers/
│   │   ├── transactions.py
│   │   ├── categories.py
│   │   ├── savings.py
│   │   ├── analysis.py
│   │   ├── imports.py            # upload XLSX/CSV
│   │   ├── banking.py            # GoCardless
│   │   └── sync.py               # push/pull (phase 3)
│   └── schemas/                  # modèles Pydantic (I/O)
├── backend/                      # EXISTANT — logique métier réutilisée
│   ├── services/                 # NOUVEAU — services purs (ex-wrappers Qt)
│   │   ├── budget_service.py
│   │   ├── category_service.py
│   │   └── analysis_service.py
│   ├── repositories/             # NOUVEAU — accès données (Postgres/SQLite)
│   ├── analysis/  importers/  categorization/  security/  sync/  banking/
│   └── db.py                     # adapté (voir §5)
├── web/                          # NOUVEAU — front React (PWA)
│   ├── src/
│   │   ├── api/                  # client REST typé
│   │   ├── store/                # IndexedDB (Dexie) + état local-first
│   │   ├── components/           # TransactionForm, Charts, ...
│   │   ├── routes/               # pages (Dashboard, Saisie, Analyse...)
│   │   └── pwa/                  # manifest, service worker
│   └── vite.config.ts
├── ui/                           # ANCIEN front QML — gelé puis retiré
└── docs/MIGRATION_WEB.md         # ce document
```

---

## 5. Couche données : SQLite → PostgreSQL

La logique métier ne doit pas connaître le SGBD. Introduction d'une **couche `repositories/`** ; les modules existants reçoivent une connexion/engine au lieu de l'ouvrir eux-mêmes.

- Court terme (dev) : SQLite conservé pour itérer vite.
- Cible (multi-user) : **PostgreSQL** via **SQLAlchemy** (ou `psycopg` + requêtes paramétrées). Recommandation : SQLAlchemy 2.0 pour découpler du dialecte SQL.

### Schéma cible (différences clés vs actuel)
- Ajout d'une table **`users`** ; ajout d'un **`user_id`** sur `transactions`, `savings`, `categories`, `subcategories` (isolation par compte).
- **Clés primaires en UUID** (et non auto-increment) → indispensable pour le local-first : un id généré hors-ligne sur deux appareils ne doit jamais entrer en collision.
- Colonnes de **sync** sur chaque table synchronisée : `updated_at` (déjà là), `deleted` (tombstone pour propager les suppressions), `rev` (numéro de révision serveur).
- Les **catégories deviennent par utilisateur** (les `DEFAULT_CATEGORIES` sont semées à la création du compte) — actuellement globales.

```sql
-- esquisse (Postgres)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    value_date DATE,
    type TEXT NOT NULL,              -- 'income' | 'expense'
    label TEXT NOT NULL,
    merchant TEXT,
    amount NUMERIC(12,2) NOT NULL,   -- NUMERIC, pas REAL (précision monétaire)
    category TEXT NOT NULL,
    subcategory TEXT,
    expense_type TEXT,               -- fixe | variable | optimisable
    balance NUMERIC(12,2),
    account TEXT,
    bank TEXT,
    import_hash TEXT,
    deleted BOOLEAN NOT NULL DEFAULT false,
    rev BIGINT NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (user_id, import_hash)    -- idempotence import, désormais par user
);
-- savings, categories, subcategories : même logique (+user_id, +deleted, +rev)
```

> Note : `amount` passe de `REAL` à `NUMERIC` pour éviter les erreurs d'arrondi monétaires. Migration de données à prévoir.

---

## 6. Contrats d'API REST (esquisse)

Tous les endpoints sont sous `/api`, protégés par JWT (sauf auth), et scoping implicite sur l'utilisateur courant.

### Auth
- `POST /api/auth/register` `{email, password}` → `{user, token}`
- `POST /api/auth/login` `{email, password}` → `{token}`
- `GET  /api/auth/me` → `{user}`

### Transactions
- `GET    /api/transactions?from&to&type&category` → `[Transaction]`
- `POST   /api/transactions` `{date, type, label, amount, category, subcategory?}` → `Transaction`
- `PATCH  /api/transactions/{id}` → `Transaction`
- `DELETE /api/transactions/{id}` → `204`
- `GET    /api/summary` → `{total_income, total_expenses, balance, total_savings}` *(ex-`BudgetManager.get_total_*`)*

### Catégories *(mappe `categories.py`)*
- `GET/POST /api/categories`, `PATCH/DELETE /api/categories/{id}`
- `GET/POST /api/subcategories`, `PATCH/DELETE /api/subcategories/{id}`

### Épargne *(mappe `BudgetManager.update_savings` / `set_savings_target`)*
- `GET  /api/savings` → `{amount, target_amount, description}`
- `PUT  /api/savings` `{amount}` ; `PUT /api/savings/target` `{target}`

### Analyse *(mappe `SpendingAnalyzer`)*
- `GET /api/analysis/anomalies?z_threshold=2.0`
- `GET /api/analysis/trends?months_back=6`
- `GET /api/analysis/recurrences?min_months=3&cv_threshold=0.15`
- `GET /api/analysis/bank-fees`
- `GET /api/analysis/overdraft`
- `GET /api/analysis/spikes?threshold=2.5&min_occurrences=3`

### Import *(mappe `import_statement` + `RulesEngine`)*
- `POST /api/imports/boursorama` (multipart : fichier .xlsx/.csv) → `{rows_read, imported, skipped_duplicates, skipped_invalid, uncategorized}`

### Banque
- `GET /api/banking/institutions?country=`, `POST /api/banking/connect`, `POST /api/banking/sync`

### Sync (phase 3)
- `POST /api/sync/pull` `{since_rev}` → `{changes[], server_rev}`
- `POST /api/sync/push` `{changes[]}` → `{applied[], conflicts[]}`

---

## 7. Modèle local-first & sync

- **Source de vérité locale** : IndexedDB (Dexie). L'UI lit/écrit en local → instantané, marche hors-ligne.
- **File d'attente d'envoi** : chaque mutation locale est journalisée (outbox) avec son `id` (UUID) et un horodatage.
- **Sync** : au retour réseau, `push` envoie l'outbox, `pull` récupère les changements depuis `since_rev`.
- **Conflits** : stratégie initiale **last-write-wins** sur `updated_at` (simple, suffisant pour un usage perso/familial). Les CRDT sont hors scope sauf besoin avéré.
- **Suppressions** : propagées via tombstones (`deleted = true`), purgées après sync confirmée.

---

## 8. Sécurité & chiffrement (phasé)

| Phase | Modèle | Où chiffre-t-on ? | Analyse Python |
|---|---|---|---|
| 1–2 (maintenant) | **Pragmatique** | HTTPS en transit + chiffrement au repos côté serveur (`encryption.py`) | ✅ côté serveur, sur données déchiffrées en mémoire |
| 3 (plus tard, optionnel) | **Zéro-knowledge E2EE** | Côté client (WebCrypto) | ⚠️ devrait migrer côté client (TS) |

- **Auth** : mots de passe hachés (argon2/bcrypt), JWT court + refresh token.
- **Transport** : HTTPS obligatoire (Caddy/nginx en reverse proxy).
- Le passage éventuel au zéro-knowledge est **non bloquant** : il est isolé derrière la couche de (dé)chiffrement.

---

## 9. Plan des phases (livrables)

| Phase | Contenu | Livrable vérifiable |
|---|---|---|
| **0** | Extraire la logique des wrappers Qt → `backend/services/*` purs. App QML branchée sur les services. | Tests verts + app desktop inchangée |
| **1** | FastAPI + auth multi-user + couche `repositories/` + front React **en ligne**. | CRUD + analyse + import accessibles dans le navigateur |
| **2** | PWA : manifest + service worker + IndexedDB. | App installable sur mobile + lecture hors-ligne |
| **3** | Sync push/pull + résolution de conflits. (+ E2EE si retenu) | Écriture hors-ligne réconciliée entre 2 appareils |

> Chaque phase est commitée au fil des étapes validées, et `changelog.md` + version sont tenus à jour (bugs documentés dans `BUGS.md`).

---

## 10. Décisions ouvertes / risques

1. **ORM** : SQLAlchemy 2.0 (recommandé) vs SQL brut paramétré. Impacte l'effort de la couche `repositories/`.
2. **React** : framework (Vite + React Router) vs **Next.js**. L'utilisateur a écarté Next/Node côté back, mais Next reste possible en pur front statique — à confirmer. Par défaut : **Vite + React** (SPA/PWA simple).
3. **Lib de charts** : Recharts (simple) vs ECharts (puissant) — remplace QtCharts.
4. **Migration des données existantes** (`budget.db` → Postgres, `REAL` → `NUMERIC`, ajout `user_id`/UUID) : script dédié à prévoir.
5. **GoCardless en multi-user** : isolation des tokens/requisitions par utilisateur (secrets par compte).
6. **Hébergement concret** du serveur de sync (VPS/home server) : à définir avant la phase 3.

---

*Document de référence — à valider avant d'attaquer la Phase 0.*

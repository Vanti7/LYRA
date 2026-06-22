# BUGS & LIMITATIONS

## À corriger / À investiguer

### [Comptes] Patrimoine doublé : même compte compté deux fois (zéros initiaux)

- **Symptôme** : patrimoine total très surévalué (positif alors qu'il devrait être négatif).
- **Constat** : un même compte Boursorama apparaissait **deux fois** (`40953954` et `00040953954`) car l'export de juin écrivait le numéro avec des zéros initiaux. L'agrégation les traitait comme deux comptes et **additionnait l'ancien solde** (mai, +2806 €) au solde réel (juin, -655 €).
- ✅ **CORRIGÉ (v0.12.1)** : `backend/services/account_service.py::normalize_account()` retire les zéros initiaux des numéros purement numériques ; l'agrégation groupe par (compte normalisé, banque), et la normalisation est aussi appliquée à la sortie des transactions (cohérence du filtre par compte). Patrimoine réel recalculé : **-624,81 €**.

### [Catégories] Connexion non fermée sur erreur → « database is locked »

- **Symptôme** : après une tentative d'ajout de catégorie en doublon (réponse 409), la requête suivante (modification/suppression) échouait avec `sqlite3.OperationalError: database is locked`.
- **Constat** : `backend/categories.py` (`add_category`, `update_category`, `delete_category`) ne fermait pas la connexion en cas d'exception (pas de `try/finally`) et ne faisait pas de `rollback`. Sur `IntegrityError` (contrainte de nom unique), la transaction implicite restait ouverte avec un verrou, bloquant les écritures suivantes dans le même thread.
- ✅ **CORRIGÉ (v0.10.1)** : `try` / `except: rollback()` / `finally: close()` sur les trois fonctions d'écriture.

### [DB] Migration legacy destructrice + colonne `subcategory` manquante (suite du bug v0.9.3)

- **Symptôme** : au démarrage de l'API (`uvicorn api.main:app`), `init_db()` plante avec `sqlite3.OperationalError: no such column: subcategory`. Plus grave : même sans ce crash, la migration aurait exécuté un `DROP TABLE transactions` puis remplacé la table par une `transactions_new` vide, effaçant les 244 transactions réelles.
- **Constat** : la `budget.db` réelle contenait encore les tables legacy `incomes`/`expenses` (vides) **et** une `transactions_new` résiduelle d'une migration interrompue. La garde v0.9.3 (« migrer si incomes/expenses existent ») se déclenchait donc malgré tout, et (1) la migration lisait une colonne `subcategory` absente des tables legacy, (2) elle droppait la vraie table `transactions` peuplée.
- ✅ **CORRIGÉ (v0.9.7)** : `init_db()` ne supprime/remplace plus jamais `transactions`. Il garantit son existence (`CREATE IF NOT EXISTS`), **ajoute** d'éventuelles lignes legacy (`subcategory` = `NULL` puisque absente de ces tables), supprime `incomes`/`expenses`, et nettoie la `transactions_new` résiduelle. Validé sur une copie de la base : 244 transactions préservées, tables obsolètes supprimées.

### [Épargne] « Dernière » ligne d'épargne déterminée par un timestamp à la seconde

- **Symptôme** : potentiel (non observé en usage normal). `get_savings` / `update_savings` / `set_savings_target` lisent la ligne d'épargne la plus récente via `ORDER BY updated_at DESC LIMIT 1`, avec un `updated_at` au format `CURRENT_TIMESTAMP` (précision à la seconde). Deux opérations dans la même seconde peuvent lire/copier une « dernière » ligne non déterministe.
- **Constat** : invisible en pratique (les actions utilisateur sont espacées de plusieurs secondes), mais fragile sous opérations rapides ou en test.
- **Origine** : logique historique de `BudgetManager`, extraite telle quelle dans `backend/services/budget_service.py` (Phase 0 migration web — comportement volontairement préservé).
- **Résolution prévue** : migration PostgreSQL (cf `docs/MIGRATION_WEB.md`) — `updated_at TIMESTAMPTZ` + colonne `rev` + clés UUID lèvent l'ambiguïté. Non corrigé maintenant pour ne pas modifier le comportement desktop.

### [DB] Perte de l'historique des transactions à chaque redémarrage de l'appli

- **Symptôme** : toutes les transactions disparaissent après un redémarrage (la base semble se réinitialiser).
- **Constat** : `backend/db.py::init_db()` exécutait à chaque appel la migration `incomes`/`expenses` → `transactions_new` puis faisait `DROP TABLE transactions` avant de renommer `transactions_new`. Une fois `incomes`/`expenses` supprimées (après la 1ère migration), `transactions_new` était recréée vide à chaque lancement suivant, et la vraie table `transactions` (avec tout l'historique accumulé) était quand même droppée et remplacée par cette table vide.
- **Introduit par** : commit `1f91aa0` (5 juin 2025, branche `feature/categories`, mergé sur `master`).
- ✅ **CORRIGÉ (v0.9.3)** : `init_db()` ne déclenche plus la migration que si `incomes`/`expenses` existent encore (vérification via `sqlite_master`) ; sinon elle se contente d'un `CREATE TABLE IF NOT EXISTS transactions`, sans jamais la recréer si elle existe déjà.

### [QML] Les catégories ne s'affichent plus dans l'interface

- ✅ **CORRIGÉ** : Utilisation de `model.name` et `model.id` au lieu de `modelData.name` et `modelData.id` dans CategoryManager.qml
- ✅ **CORRIGÉ** : Simplification de CategoryDelegate.qml (retrait de la propriété `category` inutilisée)
- ✅ **CORRIGÉ** : Nettoyage des imports inutiles dans CategoryManager.qml

---

### [QML] Propriété de fonction dans Dialogs.qml

- **Symptôme** : Erreur QML `Expected token ':'` sur la déclaration de propriété de fonction.
- **Constat** : Utilisation incorrecte de `property function` au lieu de `property var`.
- **Correction** : Utiliser `property var onConfirm: function() {}` dans Dialogs.qml.

---

### [QML] Warnings "Unqualified access"

- **Symptôme** : Warnings `Unqualified access` lors de l’accès aux rôles dans le delegate QML.
- **Constat** : Normal pour les rôles exposés par un modèle Python custom, peut être ignoré si l’affichage fonctionne.

---

**À relire avant chaque release pour ne pas oublier les bugs critiques non résolus.**
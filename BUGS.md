# BUGS & LIMITATIONS

## À corriger / À investiguer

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
# BUGS & LIMITATIONS

## À corriger / À investiguer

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
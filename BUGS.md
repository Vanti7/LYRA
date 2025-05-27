# BUGS & LIMITATIONS

## À corriger / À investiguer

### [QML] Les catégories ne s’affichent plus dans l’interface

- **Symptôme** : Les catégories ne s’affichent pas dans la ListView de CategoryManager.qml, alors que le modèle Python retourne bien les données (`rowCount` OK).
- **Constat** : Le delegate QML ne reçoit pas les rôles personnalisés (`name`, `type`) du modèle Python.
- **Hypothèses** :
  - Problème d’accès aux rôles personnalisés dans le delegate QML.
  - Problème de passage du modèle Python à QML (context property, casse, etc.).
  - Delegate QML mal configuré ou ListView non instanciée.
- **À faire** :
  - Vérifier la méthode `roleNames` dans le modèle Python.
  - Tester l’accès aux rôles dans le delegate (`name`, `type`, `modelData`, etc.).
  - Tester la ListView avec un ListModel QML natif pour isoler le problème.
  - Vérifier la console QML pour les logs du delegate.
  - S’assurer que les propriétés QML ne commencent pas par une majuscule.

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
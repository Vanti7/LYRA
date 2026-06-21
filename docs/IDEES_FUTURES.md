# 💡 IDÉES FUTURES - LYRA

## 📌 RÈGLE D'OR
**NE PAS IMPLÉMENTER CES IDÉES MAINTENANT !**
Ce fichier sert à capturer les idées sans se disperser de l'objectif courant.

> ⚠️ **Note de réalité (audit 2026-06-21)** : contrairement à ce qui était
> écrit dans une ancienne version de ce fichier, l'intégration bancaire
> **GoCardless n'est PAS implémentée** dans le repo (aucun fichier `banking/`,
> `BankManager.py`, `gocardless` sur aucune branche). Le premier vrai chemin
> d'import bancaire est l'**importeur Boursorama** (`backend/importers/`).

---

## 🎯 CAPTURE DE SCOPE — session "import Boursorama" (2026-06-21)

Idées sorties du périmètre verrouillé de la session, notées ici pour plus tard :

- [ ] **Sous-catégories** : récupérer `subcategory_model.py` + `TransactionEditor.qml`
      de la branche `origin/feature/categories` (déjà codées, jamais mergées).
- [ ] **UI QML de l'import** : écran d'import de relevé (drag & drop du fichier
      Boursorama, prévisualisation, mapping manuel des lignes non catégorisées).
- [ ] **Sync/Sécurité E2EE** : `backend/security/encryption.py` +
      `backend/sync/sync_manager.py` existent sur `origin/feature/secure-sync`
      (parqués, hors scope, non branchés à l'app).
- [ ] **Apprentissage des règles** : proposer automatiquement une règle YAML
      quand une ligne "Non catégorisé" est catégorisée à la main.
- [ ] **Import multi-banques** : généraliser l'importeur (format pivot) au-delà
      de Boursorama.
- [ ] **Réécriture du signe des montants** : aujourd'hui les dépenses sont
      stockées `amount=abs()` + `type='expense'` (convention existante du repo).
      Envisager un stockage signé unique + colonne calculée.

---

## 🚀 FONCTIONNALITÉS AVANCÉES

### Notifications et Alertes
- [ ] Notifications push pour seuils de budget
- [ ] Alertes de dépassement en temps réel
- [ ] Rappels de paiements récurrents
- [ ] Alertes de frais bancaires

### Export et Import
- [ ] Export PDF avec graphiques personnalisés
- [ ] Export Excel / CSV pour intégration comptable
- [ ] Import depuis d'autres applications de budget

### Synchronisation Cloud
- [ ] Synchronisation automatique en arrière-plan
- [ ] Mode hors ligne avec sync différée
- [ ] Sauvegarde automatique chiffrée

---

## 🤖 INTELLIGENCE ARTIFICIELLE

### Catégorisation Automatique
- [ ] ML pour détecter les catégories (au-delà des règles regex)
- [ ] Apprentissage des habitudes utilisateur
- [ ] Suggestions intelligentes

### Prédictions et Analyses
- [ ] Prédiction des dépenses futures
- [ ] Analyse des tendances saisonnières
- [ ] Recommandations d'épargne et d'optimisation

---

## 🏦 INTÉGRATIONS BANCAIRES

### APIs Bancaires (aucune implémentée à ce jour)
- [ ] GoCardless / Nordigen (Open Banking européen)
- [ ] Tink, Plaid
- [ ] APIs bancaires françaises

### Multi-Banques
- [ ] Support de plusieurs banques simultanées
- [ ] Gestion des cartes de crédit

---

## 📊 ANALYSE ET RAPPORTS
- [ ] Rapports mensuels/annuels automatisés
- [ ] Comparaisons avec périodes précédentes
- [ ] Projections financières
- [ ] Heatmaps de dépenses

---

## 🔒 SÉCURITÉ ET PERFORMANCE
- [ ] Chiffrement local des données sensibles (cf. branche secure-sync)
- [ ] Authentification (biométrique / multi-facteurs)
- [ ] Optimisation mémoire pour gros volumes d'import

---

## 🌐 / 📱 AUTRES PLATEFORMES (hors scope PC)
- [ ] Version Web (PWA)
- [ ] Applications mobiles iOS / Android

---

## 📝 NOTES POUR L'AVENIR

### Idées Spontanées
- [ ] [Date] - [Idée] - [Impact] - [Complexité]

---

**🎯 RAPPEL : ces idées sont pour plus tard. L'objectif courant prime.**

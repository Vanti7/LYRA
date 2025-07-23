# 🏗️ Structure Globale du Projet Lyra

## 📁 Vue d'Ensemble

```
Lyra/
├── 📚 docs/                    # Documentation de planification
│   ├── README.md              # Guide d'utilisation de la doc
│   ├── ROADMAP_LYRA.md        # Roadmap complète du projet
│   ├── ROADMAP_LYRA.pdf       # Version PDF imprimable
│   ├── SUIVI_PROGRESSION.md   # Suivi quotidien des tâches
│   └── IDEES_FUTURES.md       # Capteur d'idées futures
│
├── 🔧 backend/                 # Logique métier et API
│   ├── models/                # Modèles de données
│   ├── banking/               # Intégration bancaire
│   ├── analysis/              # Analyse des dépenses
│   ├── BudgetManager.py       # Gestionnaire de budget
│   ├── BankManager.py         # Gestionnaire bancaire
│   ├── categories.py          # Gestion des catégories
│   └── db.py                  # Base de données
│
├── 🎨 ui/                      # Interface utilisateur
│   ├── components/            # Composants QML
│   └── main.qml              # Interface principale
│
├── 📄 Documentation
│   ├── readme.md              # README principal
│   ├── changelog.md           # Historique des changements
│   ├── features.md            # Fonctionnalités
│   ├── BUGS.md               # Bugs connus
│   ├── GUIDE_CONNEXION_BANCAIRE.md
│   ├── README_BANKING.md
│   └── config_gocardless.md
│
├── ⚙️ Configuration
│   ├── requirements.txt       # Dépendances Python
│   ├── .gitignore            # Fichiers ignorés par Git
│   ├── env.example           # Exemple de configuration
│   └── categories_backup.csv # Sauvegarde des catégories
│
├── 💾 Données
│   └── budget.db             # Base de données SQLite
│
├── 🐍 Environnement
│   └── venv/                 # Environnement virtuel Python
│
└── 🚀 Point d'entrée
    └── main.py               # Application principale
```

## 🔧 Backend - Architecture Technique

### 📊 Models (Modèles de Données)
```
backend/models/
├── transaction_model.py       # Modèle des transactions
├── category_model.py          # Modèle des catégories
├── subcategory_model.py       # Modèle des sous-catégories
├── chart_data.py             # Données pour graphiques
├── CategoryExpense_model.py   # Modèle dépenses par catégorie
└── CategoryIncome_model.py    # Modèle revenus par catégorie
```

### 🏦 Banking (Intégration Bancaire)
```
backend/banking/
├── web_server.py             # Serveur web pour callbacks
├── models/                   # Modèles bancaires
├── services/                 # Services bancaires
└── api/                      # APIs bancaires
```

### 📈 Analysis (Analyse)
```
backend/analysis/
├── spending_analyzer.py      # Analyseur de dépenses
└── spending_analyzer_model.py # Modèle d'analyse
```

### 🎯 Gestionnaires Principaux
- **BudgetManager.py** : Gestion du budget et des transactions
- **BankManager.py** : Intégration GoCardless et synchronisation
- **categories.py** : Gestion des catégories de dépenses
- **db.py** : Interface base de données SQLite

## 🎨 UI - Interface Utilisateur

### 🧩 Components (Composants QML)
```
ui/components/
├── main.qml                  # Interface principale
├── BankManager.qml           # Gestion bancaire
├── BudgetCharts.qml          # Graphiques de budget
├── CategoryManager.qml        # Gestion des catégories
├── TransactionForm.qml        # Formulaire de transaction
├── TransactionEditor.qml      # Éditeur de transactions
├── TransactionDetails.qml     # Détails des transactions
├── SpendingAnalysis.qml       # Analyse des dépenses
├── BalanceChart.qml          # Graphique de solde
├── ExpensesPieChart.qml      # Graphique en secteurs
├── CategoryDelegate.qml       # Délégué catégorie
├── SubcategoryDelegate.qml    # Délégué sous-catégorie
├── ExpenseRow.qml            # Ligne de dépense
├── IncomeRow.qml             # Ligne de revenu
└── Dialogs.qml              # Boîtes de dialogue
```

## 📚 Documentation

### 🎯 Planification (docs/)
- **ROADMAP_LYRA.md** : Plan de développement complet
- **ROADMAP_LYRA.pdf** : Version imprimable
- **SUIVI_PROGRESSION.md** : Suivi quotidien
- **IDEES_FUTURES.md** : Capteur d'idées
- **README.md** : Guide d'utilisation

### 📖 Documentation Technique
- **readme.md** : Documentation principale
- **changelog.md** : Historique des versions
- **features.md** : Fonctionnalités disponibles
- **BUGS.md** : Bugs connus et solutions
- **GUIDE_CONNEXION_BANCAIRE.md** : Guide connexion bancaire
- **README_BANKING.md** : Documentation bancaire
- **config_gocardless.md** : Configuration GoCardless

## ⚙️ Configuration

### 🔧 Fichiers de Configuration
- **requirements.txt** : Dépendances Python
- **.gitignore** : Fichiers ignorés par Git
- **env.example** : Exemple de variables d'environnement

### 💾 Données
- **budget.db** : Base de données SQLite
- **categories_backup.csv** : Sauvegarde des catégories

## 🚀 Points d'Entrée

### 🐍 Application Principale
- **main.py** : Point d'entrée de l'application PyQt6

## 📊 État Actuel du Projet

### ✅ Fonctionnalités Implémentées
- [x] Interface utilisateur PyQt6/QML
- [x] Gestion des transactions
- [x] Gestion des catégories
- [x] Intégration GoCardless
- [x] Analyse des dépenses
- [x] Graphiques et visualisations
- [x] Base de données SQLite

### 🔄 En Cours de Développement
- [ ] Synchronisation sécurisée (Sprint 1.1)
- [ ] API REST avec FastAPI
- [ ] Base de données cloud PostgreSQL

### 📋 Prochaines Étapes
1. **Sprint 1.1** : Synchronisation Sécurisée
2. **Sprint 1.2** : Améliorations Interface PC
3. **Sprint 1.3** : Intelligence Artificielle
4. **Sprint 1.4** : Tests et Optimisation

## 🎯 Recommandations

### 📁 Organisation
- ✅ Structure claire et logique
- ✅ Séparation backend/frontend
- ✅ Documentation complète
- ✅ Configuration centralisée

### 🔧 Améliorations Suggérées
- [ ] Ajouter des tests unitaires
- [ ] Implémenter la synchronisation cloud
- [ ] Optimiser les performances
- [ ] Améliorer la sécurité

### 📚 Documentation
- ✅ Documentation de planification complète
- ✅ Guide d'utilisation
- ✅ Structure documentée
- ✅ Roadmap détaillée

**🎯 Le projet est bien structuré et prêt pour le développement focalisé !** 
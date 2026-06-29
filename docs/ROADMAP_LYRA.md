# 🚀 ROADMAP LYRA - Plan de Développement Multi-Plateformes

---

## 📋 RÉSUMÉ EXÉCUTIF

**Objectif** : Transformer Lyra en application de gestion de budget multi-plateformes sécurisée et intelligente.

**Vision** : Une expérience utilisateur fluide et sécurisée sur PC, Web, iOS et Android avec synchronisation automatique.

**Timeline** : 12-18 mois pour une solution complète.

---

## ✅ ÉTAT ACTUEL (mis à jour le 2026-06-22)

> **Pivot assumé** : on exécute l'**Option A (PC → Web)**. Le desktop PyQt6/QML
> reste fonctionnel, mais l'effort porte désormais sur la version **web** (React
> PWA + FastAPI), cible « le budget partout ». Cf `docs/MIGRATION_WEB.md`.

**Déjà livré (branche `feature/web-migration`)**
- ✅ Backend Python découplé de Qt en services purs (budget, banque, analyse) — réutilisables par l'API
- ✅ **API REST FastAPI** : transactions, synthèse, épargne, banque (GoCardless), analyse — doc auto `/docs`
- ✅ **Front React + Vite + Tailwind v4 + PWA**, mobile-first, identité visuelle premium « midnight blue »
- ✅ Application **multi-vues** (react-router) : Accueil · Transactions (recherche/filtre) · Analyse
- ✅ **Graphiques** interactifs (donut dépenses par catégorie + flux mensuels, Recharts)
- ✅ Import Boursorama (XLSX/CSV) + moteur de règles (catégorisation regex) — côté moteur, testés
- ✅ Suite de tests (65) verte

**Reste à faire (Phase 2 Web)**
- ⬜ Gestion des catégories (écran + API CRUD) — *en cours*
- ⬜ Import Boursorama exposé via le web (upload)
- ✅ **Auth multi-user** (SQLite + cookie de session httpOnly) : table `users`, `AuthService` (bcrypt + sessions révocables), `/api/auth/*`, cloisonnement de tous les services par `user_id`, front (login/register + garde de routes). Smoke test live validé le 2026-06-25. Migration PostgreSQL reportée au déploiement concurrent.
  - ⬜ **TODO — Commit 5 : durcissement prod de l'auth** (avant déploiement HTTPS) : cookie `secure=True` + `SameSite` adapté au cross-site, origines CORS de prod, le tout activé par une variable d'env type `LYRA_ENV=prod`. Cf `api/routers/auth.py::_set_session_cookie` (TODO déjà en place) et `api/main.py::ALLOWED_ORIGINS`.
- ⬜ Offline (IndexedDB) puis synchronisation chiffrée entre appareils (= Phase 3 « local-first »)

> Stack effectif : Recharts (au lieu de Chart.js/D3), Tailwind v4, TypeScript, react-router.

---

## 🎯 PHASE 1 : FINALISATION VERSION PC (2-3 mois)

### **SPRINT 1.1 : Synchronisation Sécurisée (2 semaines)**

#### 🎯 Objectifs
- [ ] API REST sécurisée avec FastAPI
- [ ] Intégration synchronisation dans PyQt6
- [ ] Base de données cloud PostgreSQL

#### 📋 Tâches Détaillées
- [ ] **Backend API**
  - [ ] Endpoints d'authentification (`/auth/login`, `/auth/register`)
  - [ ] Endpoints de synchronisation (`/sync/data`)
  - [ ] Chiffrement E2E des données (Fernet)
  - [ ] Gestion des sessions JWT
  - [ ] Validation des données (Pydantic)

- [ ] **Intégration PyQt6**
  - [ ] Gestionnaire de synchronisation (`SecureSyncManager`)
  - [ ] Interface utilisateur pour la sync
  - [ ] Synchronisation automatique (30 min)
  - [ ] Gestion des erreurs et retry

- [ ] **Base de données**
  - [ ] Migration PostgreSQL
  - [ ] Chiffrement au niveau base
  - [ ] Gestion des conflits de sync
  - [ ] Backup automatique

#### 📊 Livrables
- API REST fonctionnelle
- Interface de synchronisation dans Lyra PC
- Base de données cloud opérationnelle

---

### **SPRINT 1.2 : Améliorations Interface PC (2 semaines)**

#### 🎯 Objectifs
- [ ] Interface utilisateur moderne et responsive
- [ ] Fonctionnalités d'export/import
- [ ] Notifications et alertes

#### 📋 Tâches Détaillées
- [ ] **Interface utilisateur**
  - [ ] Thèmes clair/sombre
  - [ ] Animations et transitions
  - [ ] Responsive design
  - [ ] Raccourcis clavier

- [ ] **Fonctionnalités avancées**
  - [ ] Export PDF/Excel/CSV
  - [ ] Import depuis autres applications
  - [ ] Rapports automatisés
  - [ ] Notifications push

- [ ] **Performance**
  - [ ] Optimisation mémoire
  - [ ] Cache intelligent
  - [ ] Chargement asynchrone

#### 📊 Livrables
- Interface moderne et responsive
- Système d'export/import complet
- Notifications fonctionnelles

---

### **SPRINT 1.3 : Intelligence Artificielle (2 semaines)**

#### 🎯 Objectifs
- [ ] Catégorisation automatique des transactions
- [ ] Analyse prédictive des dépenses
- [ ] Recommandations intelligentes

#### 📋 Tâches Détaillées
- [ ] **Machine Learning**
  - [ ] Modèle de classification des transactions
  - [ ] Apprentissage des habitudes utilisateur
  - [ ] Détection d'anomalies
  - [ ] Prédiction des dépenses

- [ ] **Intégration**
  - [ ] API ML dans l'application
  - [ ] Interface de suggestions
  - [ ] Feedback utilisateur
  - [ ] Amélioration continue

#### 📊 Livrables
- Système de catégorisation automatique
- Prédictions de dépenses
- Interface de recommandations

---

### **SPRINT 1.4 : Tests et Optimisation (2 semaines)**

#### 🎯 Objectifs
- [ ] Tests complets (90%+ coverage)
- [ ] Optimisation performance
- [ ] Documentation complète

#### 📋 Tâches Détaillées
- [ ] **Tests**
  - [ ] Tests unitaires (pytest)
  - [ ] Tests d'intégration
  - [ ] Tests de performance
  - [ ] Tests de sécurité

- [ ] **Optimisation**
  - [ ] Profiling mémoire
  - [ ] Optimisation requêtes DB
  - [ ] Optimisation interface
  - [ ] Cache intelligent

- [ ] **Documentation**
  - [ ] Guide utilisateur
  - [ ] Documentation technique
  - [ ] Guide déploiement
  - [ ] API documentation

#### 📊 Livrables
- Suite de tests complète
- Application optimisée
- Documentation complète

---

## 🌐 PHASE 2 : CONVERSION WEB (3-4 mois)

### **SPRINT 2.1 : Architecture Web (3 semaines)**

#### 🎯 Objectifs
- [ ] Backend API web scalable
- [ ] Frontend moderne et responsive
- [ ] Architecture PWA

#### 📋 Tâches Détaillées
- [ ] **Backend Web**
  - [ ] Migration API vers serveur web
  - [ ] Authentification web (OAuth2)
  - [ ] Gestion sessions web
  - [ ] Documentation API (Swagger)

- [ ] **Frontend**
  - [ ] Framework choisi (React/Vue.js)
  - [ ] Architecture composants
  - [ ] State management
  - [ ] Routing

#### 📊 Livrables
- API web fonctionnelle
- Architecture frontend définie

---

### **SPRINT 2.2 : Interface Web (3 semaines)**

#### 🎯 Objectifs
- [ ] Interface web complète
- [ ] Responsive design
- [ ] PWA fonctionnelle

#### 📋 Tâches Détaillées
- [ ] **Composants**
  - [ ] Dashboard principal
  - [ ] Formulaires de saisie
  - [ ] Graphiques interactifs
  - [ ] Gestion catégories

- [ ] **Responsive**
  - [ ] Mobile-first design
  - [ ] Adaptation tablette/desktop
  - [ ] PWA configuration

#### 📊 Livrables
- Interface web complète
- PWA fonctionnelle

---

### **SPRINT 2.3 : Fonctionnalités Web (3 semaines)**

#### 🎯 Objectifs
- [ ] Synchronisation temps réel
- [ ] Collaboration multi-utilisateurs
- [ ] Intégrations tierces

#### 📋 Tâches Détaillées
- [ ] **Temps réel**
  - [ ] WebSockets
  - [ ] Notifications push
  - [ ] Collaboration

- [ ] **Fonctionnalités**
  - [ ] Partage budgets
  - [ ] Export/Import web
  - [ ] Intégrations

#### 📊 Livrables
- Synchronisation temps réel
- Fonctionnalités collaboratives

---

### **SPRINT 2.4 : Déploiement Web (3 semaines)**

#### 🎯 Objectifs
- [ ] Infrastructure cloud
- [ ] Monitoring et analytics
- [ ] Sécurité et SSL

#### 📋 Tâches Détaillées
- [ ] **Infrastructure**
  - [ ] Serveur web (Nginx)
  - [ ] Base données cloud
  - [ ] CDN
  - [ ] SSL/TLS

- [ ] **Monitoring**
  - [ ] Logs et analytics
  - [ ] Performance monitoring
  - [ ] Alertes sécurité

#### 📊 Livrables
- Application web déployée
- Monitoring opérationnel

---

## 📱 PHASE 3 : APPLICATIONS MOBILES (6-8 mois)

### **SPRINT 3.1 : iOS Native (3-4 mois)**

#### 🎯 Objectifs
- [ ] Application iOS native
- [ ] Intégration Keychain
- [ ] Fonctionnalités iOS avancées

#### 📋 Tâches Détaillées
- [ ] **Application Swift**
  - [ ] Architecture MVVM
  - [ ] Interface SwiftUI
  - [ ] Intégration Keychain
  - [ ] Synchronisation API

- [ ] **Fonctionnalités iOS**
  - [ ] Widgets iOS
  - [ ] Notifications push
  - [ ] Face ID/Touch ID
  - [ ] Siri Shortcuts

#### 📊 Livrables
- Application iOS complète
- Fonctionnalités iOS natives

---

### **SPRINT 3.2 : Android Native (3-4 mois)**

#### 🎯 Objectifs
- [ ] Application Android native
- [ ] Intégration Android Keystore
- [ ] Fonctionnalités Android avancées

#### 📋 Tâches Détaillées
- [ ] **Application Kotlin**
  - [ ] Architecture MVVM
  - [ ] Interface Jetpack Compose
  - [ ] Intégration Keystore
  - [ ] Synchronisation API

- [ ] **Fonctionnalités Android**
  - [ ] Widgets Android
  - [ ] Notifications push
  - [ ] Empreinte digitale
  - [ ] Google Assistant

#### 📊 Livrables
- Application Android complète
- Fonctionnalités Android natives

---

## 🔄 PHASE 4 : ÉVOLUTIONS AVANCÉES (4-6 mois)

### **SPRINT 4.1 : IA Avancée (2-3 mois)**

#### 🎯 Objectifs
- [ ] Modèles ML avancés
- [ ] Chatbot d'assistance
- [ ] Analyse comportementale

#### 📋 Tâches Détaillées
- [ ] **Machine Learning**
  - [ ] Modèles prédictifs avancés
  - [ ] Analyse comportementale
  - [ ] Chatbot NLP
  - [ ] Recommandations personnalisées

#### 📊 Livrables
- IA avancée intégrée
- Chatbot fonctionnel

---

### **SPRINT 4.2 : Intégrations (2-3 mois)**

#### 🎯 Objectifs
- [ ] APIs bancaires multiples
- [ ] Services tiers
- [ ] Écosystème complet

#### 📋 Tâches Détaillées
- [ ] **APIs bancaires**
  - [ ] Support multi-banques
  - [ ] Synchronisation automatique
  - [ ] Notifications transactions

- [ ] **Services tiers**
  - [ ] Google Drive/Dropbox
  - [ ] Slack/Teams
  - [ ] Intégrations comptables

#### 📊 Livrables
- Intégrations bancaires multiples
- Écosystème de services

---

## 🛠️ ARCHITECTURE TECHNIQUE

### **Stack Technologique**

#### **Backend (Python)**
```
- FastAPI (API REST)
- SQLAlchemy (ORM)
- PostgreSQL (Base de données)
- Redis (Cache)
- Celery (Tâches asynchrones)
- JWT (Authentification)
- WebSockets (Temps réel)
```

#### **Frontend Web**
```
- React/Vue.js (Framework)
- TypeScript (Typage)
- Tailwind CSS (Styling)
- Chart.js/D3.js (Graphiques)
- Socket.io (WebSockets)
- PWA (Progressive Web App)
```

#### **Mobile**
```
// iOS (Swift)
- SwiftUI (Interface)
- Core Data (Stockage local)
- Keychain (Sécurité)
- Combine (Reactive)

// Android (Kotlin)
- Jetpack Compose (Interface)
- Room (Base de données)
- Android Keystore (Sécurité)
- Kotlin Coroutines (Async)
```

---

## 📊 MÉTRIQUES DE SUCCÈS

### **Phase 1 (PC)**
- [ ] **Performance** : < 2s de chargement
- [ ] **Sécurité** : 100% des données chiffrées
- [ ] **Tests** : > 90% coverage
- [ ] **Utilisateurs** : 100 utilisateurs beta

### **Phase 2 (Web)**
- [ ] **Performance** : < 1s de chargement
- [ ] **Responsive** : 100% des écrans supportés
- [ ] **PWA** : Score Lighthouse > 90
- [ ] **Utilisateurs** : 1000 utilisateurs actifs

### **Phase 3 (Mobile)**
- [ ] **App Store** : 4.5+ étoiles
- [ ] **Performance** : < 3s de lancement
- [ ] **Crash rate** : < 1%
- [ ] **Utilisateurs** : 10000+ téléchargements

---

## 🎯 RECOMMANDATION DE PRIORISATION

### **Option A : PC → Web (RECOMMANDÉE)**

#### ✅ Avantages
- Développement plus rapide
- Réutilisation du code backend
- Test des fonctionnalités sur web
- Validation du marché plus tôt
- Moins de coût de développement

#### 📅 Timeline : 6-8 mois total

### **Option B : PC → Mobile**

#### ✅ Avantages
- Expérience native optimale
- Fonctionnalités avancées (biométrie, widgets)
- Meilleure performance
- Intégration système

#### ❌ Inconvénients
- Développement plus long
- Coût plus élevé
- Validation marché plus tardive

#### 📅 Timeline : 10-12 mois total

---

## 🚀 PLAN D'ACTION IMMÉDIAT

### **Semaine 1-2 : Synchronisation PC**
1. [ ] Créer l'API REST sécurisée
2. [ ] Intégrer la synchronisation dans PyQt6
3. [ ] Tester la synchronisation basique

### **Semaine 3-4 : Interface PC**
1. [ ] Améliorer l'interface utilisateur
2. [ ] Ajouter les fonctionnalités d'export
3. [ ] Implémenter les notifications

### **Semaine 5-6 : IA Basique**
1. [ ] Implémenter la catégorisation automatique
2. [ ] Ajouter les prédictions simples
3. [ ] Tester avec des données réelles

### **Semaine 7-8 : Tests et Optimisation**
1. [ ] Écrire les tests complets
2. [ ] Optimiser les performances
3. [ ] Finaliser la documentation

---

## 📝 NOTES IMPORTANTES

### **Focus Prioritaire**
- ✅ **Rester focalisé** sur la version PC d'abord
- ✅ **Ne pas se disperser** avec trop d'idées simultanées
- ✅ **Valider chaque étape** avant de passer à la suivante
- ✅ **Tester régulièrement** avec des utilisateurs réels

### **Gestion des Idées**
- 📌 **Noter toutes les idées** dans un fichier séparé
- 📌 **Prioriser** selon l'impact et la complexité
- 📌 **Revoir la roadmap** chaque mois
- 📌 **Adapter** selon les retours utilisateurs

### **Suivi de Progression**
- 📊 **Métriques hebdomadaires** de progression
- 📊 **Rétrospectives** à la fin de chaque sprint
- 📊 **Ajustements** de la roadmap si nécessaire

---

**🎯 OBJECTIF FINAL : Une application de gestion de budget sécurisée, intelligente et multi-plateformes qui simplifie la vie financière des utilisateurs.** 
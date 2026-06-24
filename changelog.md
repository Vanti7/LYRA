## CHANGELOG

## V.0.13.0

Budgétisation — LYRA devient un vrai gestionnaire de budget

- Nouvel onglet **Budget** (mensuel, navigation ◄ ►) mêlant les trois approches :
  - **Plafonds par catégorie** : budget mensuel + dépensé/restant + barre de progression (vert/ambre/rouge selon le dépassement), édition inline, ajout/suppression
  - **À assigner** = revenus − total budgété (esprit enveloppes / base zéro)
  - **Reste à vivre** = revenus − dépensé réel
- API : table `budgets` + `BudgetPlanService` + `GET/PUT/DELETE /api/budgets`
- Suivi (dépensé vs budget) calculé côté front depuis les transactions du mois
- Navigation repensée en **barre pleine largeur à 5 onglets** : Accueil · Budget · Comptes · Transactions · Analyse
- 96 tests verts

## V.0.12.3

Analyse par période

- Le donut « Dépenses par catégorie » et l'histogramme « Flux » suivent désormais le **sélecteur de période** (ajouté aussi sur la page Analyse)
- L'histogramme **adapte sa granularité** : par jour en vue Mois, par mois en vue Année/Tout
- Agrégation calculée côté client à partir des transactions de la période (réactif, sans requête supplémentaire ; les endpoints `/api/analysis/*` restent disponibles mais ne sont plus utilisés par le front)

## V.0.12.2

Importer un relevé dans un compte existant

- API : `POST /api/imports` accepte `account`/`bank` optionnels → **rattache** les opérations importées à un compte cible (sans affecter l'idempotence, le hash ne dépend pas du compte)
- Front : écran d'import doté d'un sélecteur **« Compte cible »** (ou « Nouveau compte depuis le fichier ») ; **bouton Importer par compte** sur la page Comptes (pré-sélectionne le compte via `?account=`) ; le format banque est auto-suggéré selon le compte choisi
- 92 tests verts

## V.0.12.1

Correctif : patrimoine doublé (même compte compté deux fois)

- ✅ **CORRIGÉ** : un même compte Boursorama apparaissait deux fois selon le format du numéro (`40953954` vs `00040953954`), gonflant le patrimoine (ancien solde positif additionné au solde réel négatif). `normalize_account()` fusionne désormais ces comptes (zéros initiaux), côté agrégation **et** sortie des transactions (filtre cohérent). Voir BUGS.md
- 91 tests verts

## V.0.12.0

Patrimoine sur l'Accueil, filtre par compte, vue par période

- **Accueil** : hero **« Patrimoine total »** (somme des soldes de comptes) mis en avant, puis la synthèse de la période
- **Sélecteur de période** Jour / Mois / Année / Tout (navigation ◄ ►), partagé via le contexte et appliqué à l'Accueil et aux Transactions (synthèse + activité scopées sur la période ; mois courant par défaut)
- **Transactions** : filtre par **compte** (en plus de la recherche et du type)
- API : `account`/`bank` exposés sur `/api/transactions` (lecture défensive du schéma)
- Contexte de données : ajout du patrimoine (overview) et de la période ; synthèse de période calculée côté client
- 90 tests verts

## V.0.11.3

Import : en-têtes Revolut en français + montants robustes

- **Revolut** : prise en charge de l'en-tête **français** (`Date de début`/`Date de fin`, `Montant`, `Solde`, `Produit`) en plus de l'anglais. **N26** : candidats FR ajoutés
- Parsing des montants **auto-détecté** : virgule ou point décimal, espaces de milliers (insécables inclus), parenthèses négatives — pour toutes les banques à en-tête
- Tests : Revolut FR (virgule + milliers) + auto-détection des montants — 90 tests verts

## V.0.11.2

Écran d'import de relevés (web)

- API : `POST /api/imports` (upload multipart `.csv`/`.xlsx` + `source`) → importeur générique + moteur de règles pour la catégorisation, renvoie la synthèse ; `GET /api/imports/sources` liste les banques supportées. Ajout de la dépendance `python-multipart`
- Front : page **Import** (sélecteur de banque, upload, synthèse lues/importées/doublons/non catégorisées), accessible via le bouton « Importer un relevé » de la page Comptes ; rafraîchit toutes les vues après import (`notifyChanged`)
- Bandeau d'avertissement pour les formats `needs_validation` (SG/Bling)
- 79 tests verts

## V.0.11.1

Import multi-banques : Revolut, N26, Société Générale, Bling

- Parseur générique de relevés CSV/XLSX **à en-tête** (`backend/importers/_csv_format.py`), piloté par configuration : mapping des colonnes **par nom** (insensible à la casse/aux accents), montant unique ou colonnes Débit/Crédit, décimale ',' ou '.', parenthèses négatives
- Formats ajoutés : `revolut`, `n26` (en-têtes documentés, fiables), `sg` et `bling` (best-effort, **à valider sur un vrai export** — `needs_validation`)
- Enregistrés dans `statement_importer` ; `list_sources()` expose les banques supportées pour le futur écran d'import
- Tests par banque (Revolut / N26 / SG débit-crédit, idempotence) — 76 tests verts

## V.0.11.0

Agrégation multi-comptes (fondation « patrimoine »)

- API : `AccountService` (Python pur, défensif sur le schéma) + `GET /api/accounts` → **patrimoine total** + comptes agrégés (solde = dernier solde connu sinon net des mouvements, nb d'opérations, dernière date)
- Front : nouvel onglet **Comptes** — hero « Patrimoine total » + liste des comptes par banque (pastille, solde, opérations)
- Réorganisation de la navigation : **Accueil · Comptes · Transactions · Analyse** ; Catégories déplacé vers une icône réglages (barre du haut)
- Fondation **indépendante de la source** : import de relevés / saisie alimenteront les comptes. GoCardless étant devenu payant, l'agrégation auto passera par une alternative à définir ; l'import de relevés reste la voie gratuite
- 70 tests verts

## V.0.10.1

Gestion des catégories (API + écran) + correctif connexions

- API : router `categories` (CRUD) sur `backend/categories.py` — `GET/POST/PATCH/DELETE /api/categories`, doublon de nom → 409
- Front : nouvel onglet **Catégories** — ajout (segmenté Dépense/Revenu), listes Dépenses/Revenus, **édition inline** et **suppression**
- ✅ **CORRIGÉ** : `backend/categories.py` laissait une connexion ouverte (sans rollback) en cas d'erreur, verrouillant la base (« database is locked ») ; ajout de `try`/`rollback`/`finally close`. Voir BUGS.md
- Roadmap (`docs/ROADMAP_LYRA.md`) mise à jour : état actuel + pivot web acté
- 66 tests verts

## V.0.10.0

Restructuration du front en application multi-vues (navigation premium)

- Navigation flottante en bas (glassy) : **Accueil · Transactions · Analyse** (react-router)
- **Accueil** : solde + stats + activité récente (5 dernières, lien « Voir tout »)
- **Transactions** : formulaire d'ajout + recherche + filtre (Tous/Revenus/Dépenses) + liste complète
- **Analyse** : graphiques (donut + flux), chargés en lazy
- Contexte de données partagé (solde/transactions, refresh auto après ajout) ; lib UI partagée (formats, couleurs, styles de carte)
- Composants extraits/réutilisables (Hero, StatRow, Activity, AddTransactionForm) ; ancien Dashboard monolithique retiré
- Ajout de la dépendance `react-router-dom`

## V.0.9.9

Graphiques d'analyse (API + front)

- API : `AnalysisService` (Python pur) + endpoints `GET /api/analysis/expenses-by-category` et `GET /api/analysis/monthly-flows?months=N`, testés
- Front : section graphiques au style midnight blue — **donut** « Dépenses par catégorie » (top 6 + Autres, légende avec %/montant, total au centre) et **histogramme** « Flux mensuels » revenus/dépenses sur 6 mois, via Recharts, tooltips sombres
- Couleurs de catégorie déterministes (cohérentes avec la liste des transactions) ; rafraîchissement auto des graphiques à l'ajout d'une transaction
- Recharts chargé en `lazy` (chunk séparé) pour garder le bundle initial léger (~161 kB)
- Ajout de la dépendance `recharts`

## V.0.9.8

Identité visuelle premium du front web (DA « Cosmic Premium »)

- Refonte complète du tableau de bord : direction artistique premium, ambition concurrent Finary/Bankin', identité forte
- Fond nuit profond + halo dégradé (constellation LYRA), surfaces vitrées (glassmorphism), **accent violet** comme couleur de marque
- Typographie Inter ; carte « solde » en hero ; cartes stats à icônes (lucide-react) ; contrôle segmenté Dépense/Revenu ; pastilles de catégorie colorées ; skeletons de chargement ; état vide ; logo (mark lyre) + wordmark
- Montants en vert émeraude / rose ; ajout de la dépendance `lucide-react`
- Palette **midnight blue** assumée : base navy `#0A0E1A`, halo bleu-violet (indigo/sky/violet), surfaces vitrées à liseré bleuté

## V.0.9.7

Correctif critique de migration de base (perte de données potentielle)

- ✅ **CORRIGÉ** : `backend/db.py::init_db()` pouvait effacer l'historique des transactions au démarrage (API ou desktop) lorsque les tables legacy `incomes`/`expenses` (même vides) subsistaient — la migration exécutait un `DROP TABLE transactions`. Elle plantait aussi sur `no such column: subcategory`. `init_db()` est désormais non destructif : il ajoute les éventuelles lignes legacy puis supprime les tables obsolètes (`incomes`, `expenses`, `transactions_new`), sans jamais recréer `transactions`. Corrigé suite au démarrage de l'API sur la base réelle. Voir BUGS.md.

## V.0.9.6

Front web React (Vite + PWA) — Phase 1

- Ajout du projet front `web/` : React 18 + TypeScript + Vite 6 + Tailwind CSS v4 + vite-plugin-pwa
- Tableau de bord responsive (mobile-first) consommant l'API : cartes de synthèse (revenus/dépenses/solde/épargne), formulaire d'ajout de transaction, liste des transactions
- Client API typé (`web/src/api/client.ts`) ; thème sombre repris de l'app desktop (#1E1E1E / #4CAF50 / #F44336)
- PWA installable : manifest + service worker générés au build
- Build de production validé (`npm run build`)

## V.0.9.5

API web FastAPI (scaffold) — début Phase 1 de la migration web

- Ajout de l'application FastAPI `api/` : `api/main.py` (CORS pour le front Vite, lifespan d'initialisation du schéma, `/api/health`, doc interactive auto sur `/docs`)
- Routers consommant les services Python purs extraits en Phase 0 :
  - `api/routers/transactions.py` → `BudgetService` : `GET/POST /api/transactions`, `GET /api/summary`, `GET /api/savings`
  - `api/routers/banking.py` → `BankService` (async) : `GET /api/banking/institutions` (503 si token GoCardless absent)
- Schémas Pydantic d'entrée/sortie (`api/schemas.py`) et dépendances injectables (`api/deps.py`), surchargeables en test
- `BankService` rendu paresseux à l'usage : sa construction et `has_access_token()` ne tirent plus aiohttp
- Ajout de `tests/test_api.py` (7 tests, TestClient + base temporaire isolée) — 60 tests au total
- Dépendances web ajoutées : fastapi, uvicorn, httpx (requirements.txt)

## V.0.9.4

Préparation de la migration web — Phase 0 (refactor, sans changement fonctionnel)

- Ajout du document de conception `docs/MIGRATION_WEB.md` (cible React PWA + backend Python FastAPI, local-first avec sync, multi-user PostgreSQL, chiffrement phasé)
- Extraction de la logique budget hors de Qt : nouveau service Python pur `backend/services/budget_service.py`. `BudgetManager` (QObject) délègue désormais à ce service, sans changement de comportement pour l'app desktop QML
- Extraction de l'orchestration bancaire hors de Qt : nouveau service async `backend/services/bank_service.py` (mapping pays, connexion, comptes, transactions GoCardless), directement awaitable par FastAPI. `BankManager` (QObject) ne garde que l'event loop, les modèles QML et les signaux
- Ajout de `tests/test_budget_service.py` (8 tests) et `tests/test_bank_service.py` (8 tests) — 53 tests au total, tous verts
- 📝 Documentation d'un bug latent sur l'ordre des lignes d'épargne (voir BUGS.md)

## V.0.9.3

Import automatisé des relevés bancaires Boursorama

- Ajout de l'importeur `backend/importers/boursorama_importer.py` : lecture des exports Boursorama (XLSX/CSV, 12 colonnes), mapping vers `transactions`, idempotence par hash (date/libellé/montant/solde + index d'occurrence pour les opérations identiques le même jour)
- Ajout du moteur de catégorisation par règles regex (`backend/categorization/rules_engine.py` + `rules.yaml`) : catégorie/sous-catégorie/type (fixe, variable, optimisable)
- Extension de `backend/analysis/spending_analyzer.py` : détection des récurrences, des frais bancaires (impayés/agios/autres), des découverts et des pics de dépense
- Ajout de `scripts/demo_import.py` (démo CLI) et de la suite de tests pytest associée
- ✅ **CORRIGÉ** : `backend/db.py::init_db()` supprimait l'historique complet des transactions à chaque redémarrage de l'application (voir BUGS.md)

## v0.1.0 — Initialisation du projet

Ajouté

- Saisie salaire et charges (master)

- Sauvegarde locale dans data.json (master)

- Interface graphique minimaliste avec QML/PyQt6 (master)

## v0.2.0 — Saisie multiple de revenus et dépenses

Ajouté

- Ajout de plusieurs lignes de revenus et dépenses avec libellés explicites (feature/multi_income_expenses)

- Boutons dynamiques d'ajout et de suppression, dialogues de confirmation

- Calcul automatique des totaux et du solde

## v0.3.0 — Migration vers SQLite et cache mémoire

Ajouté

- Migration de la persistance de data.json vers SQLite (feature/sqlite)

- Cache mémoire pour limiter les accès disque

- Ajout de la colonne updated_at pour traquer la dernière modification

- Exposition des méthodes CRUD via PyQt6 et synchronisation QML

## V.0.4.0

Refonte de l'architecture pour permettre l'ajout efficace de features 

## V.0.4.1

- Correction des erreurs QML liées à l'utilisation de `onClicked` hors des composants appropriés
- Sécurisation des interactions utilisateur dans les listes (sélection, suppression)
- Nettoyage du code QML pour garantir le chargement sans erreur

## V.0.5.0

- Ajout de la gestion des catégories (table dédiée, modèle QML, CRUD)
- Sélection de la catégorie lors de la saisie d'un revenu ou d'une dépense
- Catégories par défaut ajoutées automatiquement à l'initialisation

## V.0.5.1

- Intégration complète du modèle de dépenses (affichage, ajout, synchronisation QML)
- Ajout du formulaire QML pour la saisie des dépenses avec sélection de catégorie

## V.0.5.2

- Intégration complète du modèle de revenus (affichage, ajout, synchronisation QML)
- Ajout du formulaire QML pour la saisie des revenus avec sélection de catégorie

## V.0.5.3

- Ajout des fonctions de suppression et modification de catégorie (backend)

## V.0.5.4

- Ajout d'une interface QML pour la gestion des catégories (ajout, modification, suppression)
- Synchronisation en temps réel des catégories entre l'interface et la base de données
- Amélioration de l'expérience utilisateur pour la gestion des catégories

## V.0.5.5

Correctif & améliorations

- Correction de l'exposition de la méthode `refresh()` du modèle de catégories pour la rendre accessible depuis QML
- Correction des propriétés dynamiques dans `CategoryManager.qml` pour permettre le passage du modèle en propriété
- Correction des boucles infinies lors de l'édition des catégories (utilisation de propriétés locales dans les delegates)
- Séparation claire de la gestion des catégories dans un onglet dédié
- Amélioration de la robustesse de la synchronisation QML/Python pour les catégories

## V.0.5.6

Refonte de l'interface de gestion des catégories

- Simplification de l'interface avec un affichage en deux colonnes (dépenses/revenus)
- Unification du formulaire d'ajout avec un sélecteur de type
- Optimisation des performances avec l'utilisation de Layout et ScrollView
- Implémentation des fonctionnalités d'ajout et de suppression des catégories
- Amélioration de la robustesse du modèle de données avec gestion des erreurs

## V.0.6.0

Ajout des graphiques de visualisation

- Implémentation des graphiques pour visualiser la répartition du budget
- Ajout d'un camembert pour la répartition des dépenses par catégorie
- Ajout d'un histogramme pour l'évolution des revenus et dépenses
- Mise à jour en temps réel des graphiques lors des modifications
- Intégration dans l'onglet "Tableau de bord"

## V.0.6.1

Améliorations de l'interface et des graphiques

- Réorganisation des graphiques en layout grid pour une meilleure utilisation de l'espace
- Correction du graphique d'évolution du solde avec un meilleur support des dates
- Amélioration de la mise à l'échelle automatique des axes
- Optimisation des mises à jour des données dans les modèles
- Correction de la synchronisation entre les différents composants

## V.0.6.2

Corrections et améliorations des graphiques

- Correction du problème d'affichage des dates (1970) dans le graphique d'évolution du solde
- Amélioration du format d'affichage des dates (MMM YYYY)
- Optimisation de l'utilisation de l'espace avec des tailles minimales pour les graphiques
- Ajout de marges temporelles pour une meilleure lisibilité du graphique de solde
- Ajustement dynamique du nombre de graduations sur l'axe temporel

## V.0.6.3

Corrections de bugs et améliorations de stabilité

- Correction des erreurs d'initialisation des modèles de données
- Amélioration de la gestion des dates dans les graphiques
- Correction des problèmes de layout récursifs
- Meilleure gestion des valeurs par défaut pour les graphiques vides
- Optimisation de la synchronisation des données entre Python et QML

## V.0.7.0

Refonte majeure de l'interface utilisateur

- Implémentation d'un SplitView pour séparer les graphiques et les contrôles
- Ajout d'une barre de séparation ajustable entre les zones gauche et droite
- Amélioration de la présentation du résumé financier
- Réorganisation des formulaires dans des GroupBox pour plus de clarté
- Ajout de contraintes de taille minimale pour une meilleure ergonomie

## V.0.7.1

Améliorations de l'interface et de l'expérience utilisateur

- Optimisation de la navigation avec un système d'onglets amélioré
- Séparation claire des fonctionnalités (Saisie, Détails, Catégories)
- Amélioration du contraste et de la lisibilité
- Ajout d'une vue détaillée des transactions
- Harmonisation des styles et des couleurs

## V.0.7.2

Unification et amélioration de l'interface de saisie

- Unification des formulaires de saisie des dépenses et revenus en une seule ligne
- Amélioration de l'affichage des transactions dans l'onglet détail
- Optimisation du workflow de saisie pour plus d'efficacité

## V.0.7.3

Améliorations des graphiques et de l'interface

- Ajout d'un mode d'affichage jour par jour pour le mois en cours dans le graphique d'évolution du solde
- Optimisation de la taille des graphiques pour une meilleure utilisation de l'espace
- Amélioration de la lisibilité des graphiques avec un meilleur contraste des couleurs
- Ajout d'un sélecteur pour basculer entre vue mensuelle et journalière
- Affichage des revenus et dépenses sous forme de barres dans la vue journalière

## V.0.8.0

Ajout de la gestion de l'épargne

- Implémentation du suivi de l'épargne avec dépôts et retraits
- Affichage du solde d'épargne dans le résumé financier
- Ajout d'un objectif d'épargne avec barre de progression
- Gestion distincte du solde disponible et de l'épargne
- Catégorie "Epargne" disponible pour les revenus (retraits) et les dépenses (dépôts)
- Correction de la structure de la base de données pour permettre les catégories communes aux revenus et dépenses

## V.0.9.0

Ajout de l'analyse intelligente des dépenses

- Implémentation de l'analyseur de dépenses avec détection d'anomalies
- Calcul des tendances par catégorie avec analyse statistique
- Ajout d'un nouvel onglet "Analyse" dans l'interface
- Affichage des anomalies détectées avec scores et plages habituelles
- Visualisation des tendances mensuelles par catégorie
- Intégration de logs détaillés pour le suivi des analyses
- Utilisation de numpy et scipy pour les calculs statistiques

## V.0.9.1

Corrections et améliorations de l'interface QML

- Correction de l'importation et de l'utilisation des composants QML
- Amélioration de la structure des composants avec une meilleure organisation des modules
- Correction des erreurs de chargement des composants BudgetCharts, TransactionForm et autres
- Optimisation de la gestion des imports dans les fichiers QML
- Standardisation de l'utilisation des composants à travers l'application
- Correction des problèmes de namespace dans les composants imbriqués

## V.0.9.2

Fusion des améliorations et corrections majeures

- Ajout du système de chiffrement E2EE (AES-GCM) pour les données sensibles
- Ajout de l'architecture de synchronisation avec protocole abstrait
- Correction du bug d'affichage des catégories dans CategoryManager.qml
- Simplification de CategoryDelegate.qml (retrait des propriétés inutilisées)
- Nettoyage des imports QML inutiles
- Ajout de la documentation complète de l'état du projet (ETAT_PROJET.md)
- Préparation de l'infrastructure pour la synchronisation multi-plateformes
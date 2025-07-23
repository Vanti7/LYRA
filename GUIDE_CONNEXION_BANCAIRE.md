# Guide de Connexion Bancaire - Lyra

## 🚀 Intégration Bancaire GoCardless

Lyra utilise exclusivement l'**API GoCardless** pour l'intégration bancaire. Aucun mode démonstration n'est disponible.

## 📋 Configuration Requise

### 1. Création du Compte GoCardless
- Allez sur [https://manage.gocardless.com](https://manage.gocardless.com)
- Créez un compte développeur
- Obtenez votre token d'accès dans les paramètres

### 2. Configuration du Token
- Créez un fichier `.env` à la racine du projet
- Ajoutez votre token : `GOCARDLESS_ACCESS_TOKEN=votre_token_ici`
- Redémarrez l'application

### 3. Utilisation
- Sélectionnez votre pays
- Choisissez votre banque dans la liste GoCardless
- Cliquez sur "Se connecter à la banque"
- Suivez le processus d'authentification

## 🌍 Pays Supportés

Lyra supporte **25 pays européens** via GoCardless :

- **Europe de l'Ouest** : France, Allemagne, Espagne, Italie, Pays-Bas, Belgique, Luxembourg, Irlande, Royaume-Uni
- **Europe du Nord** : Finlande, Norvège, Suède, Danemark
- **Europe de l'Est** : Pologne, République Tchèque, Hongrie, Slovaquie, Slovénie, Estonie, Lettonie, Lituanie
- **Europe du Sud** : Portugal, Malte, Chypre
- **Europe Centrale** : Autriche

## 🔒 Sécurité

- **Aucun identifiant bancaire stocké** par Lyra
- **Authentification directe** avec votre banque
- **Connexion sécurisée** via l'API GoCardless
- **Données chiffrées** en transit

## 🎯 Fonctionnalités

### Récupération des Banques GoCardless
- ✅ **Banques réelles** chargées depuis l'API GoCardless
- ✅ **Liste mise à jour** automatiquement
- ✅ **Support de 25 pays** européens
- ✅ **Aucune donnée de démonstration**

### Interface Web Transparente
- ✅ **Page web intégrée** pour l'authentification
- ✅ **Ouverture automatique** du navigateur
- ✅ **Processus guidé** étape par étape
- ✅ **Feedback en temps réel** du statut

### Synchronisation GoCardless
- ✅ **Comptes bancaires** récupérés via GoCardless
- ✅ **Soldes en temps réel** synchronisés
- ✅ **Transactions historiques** importées
- ✅ **Données réelles uniquement**

## 🔧 Configuration

### Fichier .env
```
GOCARDLESS_ACCESS_TOKEN=votre_token_ici
```

### Installation des Dépendances
```bash
pip install -r requirements.txt
```

### Lancement
```bash
python main.py
```

## 🚨 Important

- **Token GoCardless obligatoire** pour utiliser l'intégration bancaire
- **Aucun mode démonstration** disponible
- **Données réelles uniquement** via l'API GoCardless
- **Configuration requise** avant utilisation

## 🎯 Utilisation

1. **Configurez votre token GoCardless** dans le fichier `.env`
2. **Lancez Lyra** : `python main.py`
3. **Allez dans l'onglet "Banques"**
4. **Sélectionnez votre pays**
5. **Choisissez votre banque** dans la liste GoCardless
6. **Cliquez sur "Se connecter"**
7. **Suivez le processus d'authentification**

## 🚀 Avantages

1. **Données réelles** : Aucune simulation
2. **Sécurité** : Authentification directe avec la banque
3. **Transparence** : Processus clair et guidé
4. **Couvrage** : 25 pays européens supportés
5. **Fiabilité** : API GoCardless professionnelle

---

*Lyra utilise exclusivement l'API GoCardless pour une intégration bancaire sécurisée et fiable.* 
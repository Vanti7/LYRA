# Intégration Bancaire GoCardless - Lyra

## Vue d'ensemble

Lyra utilise l'API GoCardless pour l'intégration bancaire et la synchronisation des comptes. Cette intégration permet de :

- Récupérer la liste des banques disponibles par pays
- Se connecter aux comptes bancaires via l'Open Banking
- Synchroniser les soldes et transactions
- Importer automatiquement les transactions dans l'application

## Configuration

### 1. Créer un compte GoCardless

1. Allez sur [https://manage.gocardless.com](https://manage.gocardless.com)
2. Créez un compte développeur
3. Accédez à la section "API Keys" dans les paramètres développeur
4. Créez une nouvelle clé API

### 2. Configurer les variables d'environnement

1. Copiez le fichier `env.example` vers `.env` :
   ```bash
   cp env.example .env
   ```

2. Éditez le fichier `.env` et ajoutez votre token GoCardless :
   ```
   GOCARDLESS_ACCESS_TOKEN=votre_token_ici
   ```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

## Utilisation

### Mode Démonstration

Si aucun token GoCardless n'est configuré, l'application fonctionne en mode démonstration avec des données simulées.

### Mode Production

Avec un token GoCardless valide :

1. Lancez l'application : `python main.py`
2. Allez dans l'onglet "Banques"
3. Sélectionnez votre pays
4. Choisissez votre banque dans la liste
5. Cliquez sur "Se connecter à la banque"
6. Suivez le processus d'authentification de votre banque
7. Synchronisez vos comptes et importez les transactions

## Fonctionnalités

### Sélection des Banques

- Liste des banques disponibles par pays
- Support des pays : France, Allemagne, Espagne, Italie, Pays-Bas
- Interface intuitive pour la sélection

### Connexion Bancaire

- Authentification sécurisée via l'Open Banking
- Gestion des réquisitions GoCardless
- Support des redirections bancaires

### Synchronisation

- Récupération automatique des comptes
- Synchronisation des soldes en temps réel
- Import des transactions historiques

### Import des Transactions

- Import des transactions depuis le début du mois
- Catégorisation automatique (à venir)
- Détection des doublons

## Architecture Technique

### API GoCardless

L'implémentation utilise l'API GoCardless avec les endpoints suivants :

- `/institutions` - Liste des banques par pays
- `/requisitions` - Création et gestion des réquisitions
- `/accounts` - Détails des comptes bancaires
- `/accounts/{id}/balances` - Soldes des comptes
- `/accounts/{id}/transactions` - Transactions des comptes

### Gestion Asynchrone

- Utilisation d'`asyncio` pour les appels API
- Gestion des boucles d'événements Qt
- Fallback vers le mode démonstration en cas d'erreur

### Modèles QML

- `BankAccountsModel` - Affichage des comptes
- `BankTransactionsModel` - Affichage des transactions
- Signaux Qt pour la mise à jour de l'interface

## Sécurité

- Stockage sécurisé des tokens d'accès
- Chiffrement des données sensibles
- Gestion des sessions temporaires
- Pas de stockage permanent des identifiants bancaires

## Dépannage

### Erreurs courantes

1. **Token invalide** : Vérifiez votre token GoCardless
2. **Banque non trouvée** : Vérifiez que votre banque supporte l'Open Banking
3. **Connexion échouée** : Vérifiez votre connexion internet

### Logs

Les logs détaillés sont affichés dans la console pour le débogage :
- Tentatives de connexion
- Erreurs API
- Synchronisation des données

## Développement

### Ajout de nouvelles banques

1. Modifiez `backend/banking/api/gocardless.py`
2. Ajoutez le support du nouveau pays
3. Testez avec l'API GoCardless

### Personnalisation

- Modifiez les modèles QML pour l'interface
- Ajoutez de nouvelles fonctionnalités dans `BankManager`
- Étendez l'API GoCardless selon vos besoins

## Support

Pour toute question ou problème :

1. Vérifiez les logs de l'application
2. Consultez la documentation GoCardless
3. Vérifiez la configuration des variables d'environnement 
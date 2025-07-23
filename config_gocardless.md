# Configuration GoCardless pour Lyra

## Étape 1 : Créer un compte GoCardless

1. Allez sur [https://manage.gocardless.com](https://manage.gocardless.com)
2. Cliquez sur "Sign up" pour créer un compte
3. Remplissez les informations requises
4. Vérifiez votre email

## Étape 2 : Obtenir votre token d'accès

1. Connectez-vous à votre compte GoCardless
2. Allez dans "Settings" > "API Keys"
3. Cliquez sur "Create new API key"
4. Donnez un nom à votre clé (ex: "Lyra Development")
5. Copiez le token généré

## Étape 3 : Configurer l'environnement

1. Dans le dossier de votre projet Lyra, créez un fichier `.env` :
   ```bash
   # Windows
   copy env.example .env
   
   # Linux/Mac
   cp env.example .env
   ```

2. Éditez le fichier `.env` et remplacez la ligne :
   ```
   GOCARDLESS_ACCESS_TOKEN=your_gocardless_access_token_here
   ```
   
   Par votre vrai token :
   ```
   GOCARDLESS_ACCESS_TOKEN=live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

## Étape 4 : Tester l'intégration

1. Lancez l'application :
   ```bash
   python main.py
   ```

2. Allez dans l'onglet "Banques"

3. Sélectionnez votre pays (ex: France)

4. Choisissez votre banque dans la liste

5. Cliquez sur "Se connecter à la banque"

6. Suivez le processus d'authentification de votre banque

## Vérification

Si tout fonctionne correctement, vous devriez voir :

- ✅ "Connecté" au lieu de "Non connecté"
- La liste de vos comptes bancaires
- Les soldes de vos comptes
- La possibilité de synchroniser et importer des transactions

## Mode Démonstration

Si vous n'avez pas encore de token GoCardless, l'application fonctionne en mode démonstration avec des données simulées. Vous verrez :

- "Mode actuel : Démonstration" dans l'interface
- Des comptes et transactions de démonstration
- Toutes les fonctionnalités de l'interface

## Dépannage

### Erreur "Token invalide"
- Vérifiez que votre token est correctement copié
- Assurez-vous qu'il commence par "live_" ou "sandbox_"
- Vérifiez que le fichier `.env` est dans le bon dossier

### Aucune banque affichée
- Vérifiez votre connexion internet
- Assurez-vous que votre token a les bonnes permissions
- Essayez de redémarrer l'application

### Connexion échouée
- Vérifiez que votre banque supporte l'Open Banking
- Assurez-vous que votre compte bancaire est activé pour l'Open Banking
- Contactez votre banque si nécessaire

## Sécurité

- Ne partagez jamais votre token GoCardless
- Ne committez jamais le fichier `.env` dans Git
- Utilisez des tokens de test (sandbox) pour le développement
- Utilisez des tokens de production (live) uniquement en production

## Support

Pour obtenir de l'aide :

1. Consultez la documentation GoCardless : https://developer.gocardless.com/
2. Vérifiez les logs de l'application dans la console
3. Contactez le support GoCardless si nécessaire 
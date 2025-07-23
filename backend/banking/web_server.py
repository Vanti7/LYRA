import asyncio
import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from aiohttp import web, ClientSession
from aiohttp.web import Request, Response
import webbrowser
from threading import Timer

class GoCardlessWebServer:
    """
    Serveur web intégré pour gérer la connexion GoCardless.
    Gère l'authentification bancaire et les redirections de manière transparente.
    """
    
    def __init__(self, port: int = 8080):
        self.port = port
        self.app = web.Application()
        self.runner = None
        self.site = None
        self._callback_data = {}
        self._auth_url = None
        self._on_auth_complete = None
        
        # Configuration des routes
        self.app.router.add_get('/', self.handle_home)
        self.app.router.add_get('/callback', self.handle_callback)
        self.app.router.add_get('/auth', self.handle_auth)
        self.app.router.add_get('/status', self.handle_status)
        self.app.router.add_post('/complete', self.handle_complete)
        
        # Page HTML pour l'authentification
        self.auth_html = self._get_auth_html()
    
    def _get_auth_html(self) -> str:
        """Génère la page HTML pour l'authentification bancaire."""
        return """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Lyra - Connexion Bancaire</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            padding: 40px;
            max-width: 500px;
            width: 90%;
            text-align: center;
        }
        .logo {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin-bottom: 20px;
        }
        .status {
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
            font-weight: bold;
        }
        .status.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .status.info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }
        .btn {
            background: #667eea;
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 25px;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
            margin: 10px;
        }
        .btn:hover {
            background: #5a6fd8;
            transform: translateY(-2px);
        }
        .btn:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .bank-info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }
        .bank-name {
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
        .security-notice {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="logo">🏦 Lyra</div>
        
        <div id="loading" class="status info">
            <div class="spinner"></div>
            <p>Connexion à votre banque en cours...</p>
        </div>
        
        <div id="auth-form" style="display: none;">
            <div class="bank-info">
                <div class="bank-name" id="bank-name">Banque</div>
                <p>Vous allez être redirigé vers votre banque pour l'authentification.</p>
            </div>
            
            <div class="security-notice">
                <strong>🔒 Sécurisé</strong><br>
                Vos identifiants bancaires ne sont jamais transmis à Lyra.
                L'authentification se fait directement avec votre banque.
            </div>
            
            <button class="btn" onclick="startAuth()">Se connecter à ma banque</button>
            <button class="btn" onclick="cancelAuth()" style="background: #6c757d;">Annuler</button>
        </div>
        
        <div id="success" class="status success" style="display: none;">
            <h3>✅ Connexion réussie !</h3>
            <p>Votre compte bancaire a été connecté avec succès.</p>
            <p>Vous pouvez maintenant fermer cette fenêtre et retourner à Lyra.</p>
        </div>
        
        <div id="error" class="status error" style="display: none;">
            <h3>❌ Erreur de connexion</h3>
            <p id="error-message">Une erreur s'est produite lors de la connexion.</p>
            <button class="btn" onclick="retryAuth()">Réessayer</button>
            <button class="btn" onclick="cancelAuth()" style="background: #6c757d;">Annuler</button>
        </div>
    </div>
    
    <script>
        let authUrl = '';
        
        function showElement(id) {
            document.getElementById('loading').style.display = 'none';
            document.getElementById('auth-form').style.display = 'none';
            document.getElementById('success').style.display = 'none';
            document.getElementById('error').style.display = 'none';
            document.getElementById(id).style.display = 'block';
        }
        
        function startAuth() {
            if (authUrl) {
                window.location.href = authUrl;
            }
        }
        
        function cancelAuth() {
            fetch('/complete', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({status: 'cancelled'})
            }).then(() => {
                window.close();
            });
        }
        
        function retryAuth() {
            showElement('loading');
            setTimeout(() => {
                showElement('auth-form');
            }, 2000);
        }
        
        // Vérifier le statut de l'authentification
        function checkStatus() {
            fetch('/status')
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'success') {
                        showElement('success');
                        setTimeout(() => {
                            window.close();
                        }, 3000);
                    } else if (data.status === 'error') {
                        document.getElementById('error-message').textContent = data.message || 'Erreur de connexion';
                        showElement('error');
                    } else if (data.status === 'ready') {
                        authUrl = data.auth_url;
                        document.getElementById('bank-name').textContent = data.bank_name || 'Votre banque';
                        showElement('auth-form');
                    }
                })
                .catch(error => {
                    console.error('Erreur:', error);
                });
        }
        
        // Vérifier le statut toutes les 2 secondes
        setInterval(checkStatus, 2000);
        
        // Vérifier immédiatement
        checkStatus();
    </script>
</body>
</html>
        """
    
    async def start(self) -> bool:
        """Démarre le serveur web."""
        try:
            self.runner = web.AppRunner(self.app)
            await self.runner.setup()
            
            self.site = web.TCPSite(self.runner, 'localhost', self.port)
            await self.site.start()
            
            print(f"Serveur web GoCardless démarré sur http://localhost:{self.port}")
            return True
            
        except Exception as e:
            print(f"Erreur lors du démarrage du serveur web: {e}")
            return False
    
    async def stop(self):
        """Arrête le serveur web."""
        if self.runner:
            await self.runner.cleanup()
    
    async def handle_home(self, request: Request) -> Response:
        """Page d'accueil du serveur web."""
        return web.Response(text=self.auth_html, content_type='text/html')
    
    async def handle_callback(self, request: Request) -> Response:
        """Gère les callbacks de GoCardless."""
        try:
            # Récupérer les paramètres de la redirection
            requisition_id = request.query.get('ref', '')
            status = request.query.get('status', '')
            
            if status == 'success':
                self._callback_data = {
                    'requisition_id': requisition_id,
                    'status': 'success',
                    'timestamp': datetime.now().isoformat()
                }
                print(f"Authentification réussie pour la réquisition: {requisition_id}")
            else:
                self._callback_data = {
                    'status': 'error',
                    'message': f'Échec de l\'authentification: {status}',
                    'timestamp': datetime.now().isoformat()
                }
                print(f"Échec de l'authentification: {status}")
            
            # Rediriger vers la page de succès
            return web.HTTPFound('/')
            
        except Exception as e:
            print(f"Erreur lors du traitement du callback: {e}")
            return web.Response(text="Erreur", status=500)
    
    async def handle_auth(self, request: Request) -> Response:
        """Démarre le processus d'authentification."""
        try:
            # Récupérer les paramètres de la requête
            bank_id = request.query.get('bank_id', '')
            bank_name = request.query.get('bank_name', 'Votre banque')
            
            # Ouvrir la page d'authentification dans le navigateur
            auth_url = f"http://localhost:{self.port}/?bank_id={bank_id}&bank_name={bank_name}"
            webbrowser.open(auth_url)
            
            return web.json_response({
                'status': 'success',
                'message': 'Page d\'authentification ouverte'
            })
            
        except Exception as e:
            print(f"Erreur lors du démarrage de l'authentification: {e}")
            return web.json_response({
                'status': 'error',
                'message': str(e)
            }, status=500)
    
    async def handle_status(self, request: Request) -> Response:
        """Retourne le statut de l'authentification."""
        try:
            if self._callback_data.get('status') == 'success':
                return web.json_response({
                    'status': 'success',
                    'requisition_id': self._callback_data.get('requisition_id')
                })
            elif self._callback_data.get('status') == 'error':
                return web.json_response({
                    'status': 'error',
                    'message': self._callback_data.get('message', 'Erreur inconnue')
                })
            else:
                # Pas encore d'authentification, retourner les infos de la banque
                bank_id = request.query.get('bank_id', '')
                bank_name = request.query.get('bank_name', 'Votre banque')
                
                return web.json_response({
                    'status': 'ready',
                    'bank_name': bank_name,
                    'auth_url': f"http://localhost:{self.port}/auth?bank_id={bank_id}&bank_name={bank_name}"
                })
                
        except Exception as e:
            print(f"Erreur lors de la récupération du statut: {e}")
            return web.json_response({
                'status': 'error',
                'message': str(e)
            }, status=500)
    
    async def handle_complete(self, request: Request) -> Response:
        """Marque l'authentification comme terminée."""
        try:
            data = await request.json()
            status = data.get('status', 'cancelled')
            
            if status == 'cancelled':
                self._callback_data = {
                    'status': 'cancelled',
                    'timestamp': datetime.now().isoformat()
                }
            
            return web.json_response({'status': 'success'})
            
        except Exception as e:
            print(f"Erreur lors de la finalisation: {e}")
            return web.json_response({
                'status': 'error',
                'message': str(e)
            }, status=500)
    
    def get_callback_data(self) -> Dict[str, Any]:
        """Retourne les données du callback."""
        return self._callback_data.copy()
    
    def clear_callback_data(self):
        """Efface les données du callback."""
        self._callback_data = {}
    
    def set_auth_url(self, url: str):
        """Définit l'URL d'authentification."""
        self._auth_url = url
    
    def set_on_auth_complete(self, callback):
        """Définit le callback appelé quand l'authentification est terminée."""
        self._on_auth_complete = callback 
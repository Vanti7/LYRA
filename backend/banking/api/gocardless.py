import os
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import aiohttp
from dotenv import load_dotenv
from .base import BankAPI
from ..web_server import GoCardlessWebServer

class GoCardlessAPI(BankAPI):
    """
    Implémentation de l'API bancaire utilisant GoCardless.
    """
    
    def __init__(self):
        load_dotenv()
        self._access_token = os.getenv("GOCARDLESS_ACCESS_TOKEN")
        self._base_url = "https://api.gocardless.com"
        self._session = None
        self._requisition = None
        self._institution_id = None
        self._web_server = None
        
    async def _get_session(self) -> aiohttp.ClientSession:
        """Retourne une session HTTP avec les headers d'authentification."""
        if not self._session:
            headers = {
                "Authorization": f"Bearer {self._access_token}",
                "GoCardless-Version": "2015-07-06",
                "Content-Type": "application/json"
            }
            self._session = aiohttp.ClientSession(headers=headers)
        return self._session
    
    async def _start_web_server(self) -> bool:
        """Démarre le serveur web pour l'authentification."""
        if not self._web_server:
            self._web_server = GoCardlessWebServer(port=8080)
            return await self._web_server.start()
        return True
    
    async def _stop_web_server(self):
        """Arrête le serveur web."""
        if self._web_server:
            await self._web_server.stop()
            self._web_server = None
    
    async def connect(self, credentials: Dict[str, str]) -> bool:
        """
        Établit une connexion avec GoCardless via l'interface web.
        
        Args:
            credentials: {
                "institution_id": str,  # ID de la banque
                "bank_name": str,       # Nom de la banque
                "redirect_uri": str,    # URI de redirection après auth
                "agreement": bool       # Accord de l'utilisateur
            }
        """
        try:
            # Démarrer le serveur web
            if not await self._start_web_server():
                print("Impossible de démarrer le serveur web")
                return False
            
            self._institution_id = credentials["institution_id"]
            bank_name = credentials.get("bank_name", "Votre banque")
            
            # Créer une réquisition via l'API GoCardless
            session = await self._get_session()
            
            requisition_data = {
                "requisitions": {
                    "institution_id": self._institution_id,
                    "redirect_uri": f"http://localhost:8080/callback",
                    "reference": f"lyra_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "agreements": [credentials.get("agreement_id", "")] if credentials.get("agreement_id") else []
                }
            }
            
            async with session.post(
                f"{self._base_url}/requisitions",
                json=requisition_data
            ) as response:
                if response.status == 201:
                    data = await response.json()
                    self._requisition = data["requisitions"]
                    
                    # Ouvrir la page d'authentification dans le navigateur
                    auth_url = f"http://localhost:8080/?bank_id={self._institution_id}&bank_name={bank_name}"
                    
                    # Importer webbrowser ici pour éviter les problèmes d'import
                    import webbrowser
                    webbrowser.open(auth_url)
                    
                    print(f"Page d'authentification ouverte pour {bank_name}")
                    print("En attente de l'authentification utilisateur...")
                    
                    # Attendre l'authentification
                    return await self._wait_for_authentication()
                else:
                    error_text = await response.text()
                    print(f"Erreur lors de la création de la réquisition: {error_text}")
                    return False
                    
        except Exception as e:
            print(f"Erreur lors de la connexion à GoCardless : {e}")
            return False
    
    async def _wait_for_authentication(self, timeout: int = 300) -> bool:
        """
        Attend que l'utilisateur complète l'authentification.
        
        Args:
            timeout: Timeout en secondes (5 minutes par défaut)
            
        Returns:
            bool: True si l'authentification réussit
        """
        start_time = datetime.now()
        
        while (datetime.now() - start_time).seconds < timeout:
            try:
                # Vérifier le statut de l'authentification
                callback_data = self._web_server.get_callback_data()
                
                if callback_data.get('status') == 'success':
                    print("✅ Authentification réussie !")
                    return True
                elif callback_data.get('status') == 'error':
                    print(f"❌ Échec de l'authentification: {callback_data.get('message')}")
                    return False
                elif callback_data.get('status') == 'cancelled':
                    print("❌ Authentification annulée par l'utilisateur")
                    return False
                
                # Attendre 2 secondes avant de vérifier à nouveau
                await asyncio.sleep(2)
                
            except Exception as e:
                print(f"Erreur lors de l'attente de l'authentification: {e}")
                await asyncio.sleep(2)
        
        print("⏰ Timeout de l'authentification")
        return False
    
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Récupère la liste des comptes bancaires.
        """
        if not self._requisition:
            return []
            
        try:
            session = await self._get_session()
            accounts = []
            
            # Récupérer les comptes de la réquisition
            requisition_id = self._requisition["id"]
            
            async with session.get(
                f"{self._base_url}/requisitions/{requisition_id}"
            ) as response:
                if response.status == 200:
                    requisition_data = await response.json()
                    
                    # Pour chaque compte dans la réquisition
                    for account_id in requisition_data["requisitions"]["accounts"]:
                        account_details = await self._get_account_details(account_id)
                        if account_details:
                            accounts.append(account_details)
            
            return accounts
            
        except Exception as e:
            print(f"Erreur lors de la récupération des comptes : {e}")
            return []
    
    async def _get_account_details(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Récupère les détails d'un compte spécifique."""
        try:
            session = await self._get_session()
            
            # Récupérer les détails du compte
            async with session.get(
                f"{self._base_url}/accounts/{account_id}"
            ) as response:
                if response.status == 200:
                    account_data = await response.json()
                    account = account_data["accounts"]
                    
                    # Récupérer le solde du compte
                    balance = await self._get_account_balance(account_id)
                    
                    return {
                        "id": account_id,
                        "name": account.get("name", "Compte"),
                        "type": account.get("cash_account_type", "").lower(),
                        "balance": balance,
                        "currency": account.get("currency", "EUR"),
                        "bank_id": self._institution_id,
                        "bank_name": "",  # À récupérer séparément
                        "last_update": datetime.now(),
                        "account_number": account.get("cash_account_number"),
                        "iban": account.get("iban"),
                        "bic": account.get("bic")
                    }
            
            return None
            
        except Exception as e:
            print(f"Erreur lors de la récupération des détails du compte {account_id}: {e}")
            return None
    
    async def _get_account_balance(self, account_id: str) -> float:
        """Récupère le solde d'un compte."""
        try:
            session = await self._get_session()
            
            async with session.get(
                f"{self._base_url}/accounts/{account_id}/balances"
            ) as response:
                if response.status == 200:
                    balance_data = await response.json()
                    balances = balance_data["balances"]
                    
                    # Trouver le solde disponible
                    available_balance = next(
                        (b for b in balances if b["balance_type"] == "available"),
                        balances[0] if balances else None
                    )
                    
                    if available_balance:
                        return float(available_balance["balance_amount"]["amount"])
            
            return 0.0
            
        except Exception as e:
            print(f"Erreur lors de la récupération du solde du compte {account_id}: {e}")
            return 0.0
    
    async def get_transactions(
        self,
        account_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Récupère les transactions pour un compte donné.
        """
        if not self._requisition:
            return []
            
        try:
            session = await self._get_session()
            
            # Construire les paramètres de requête
            params = {}
            if start_date:
                params["date_from"] = start_date.strftime("%Y-%m-%d")
            if end_date:
                params["date_to"] = end_date.strftime("%Y-%m-%d")
            
            async with session.get(
                f"{self._base_url}/accounts/{account_id}/transactions",
                params=params
            ) as response:
                if response.status == 200:
                    transactions_data = await response.json()
                    transactions = transactions_data.get("transactions", {}).get("booked", [])
                    
                    # Conversion des transactions au format attendu
                    formatted_transactions = []
                    for transaction in transactions:
                        try:
                            amount = float(transaction["transaction_amount"]["amount"])
                            transaction_type = "debit" if amount < 0 else "credit"
                            
                            formatted_transactions.append({
                                "id": transaction.get("transaction_id", ""),
                                "account_id": account_id,
                                "date": datetime.strptime(
                                    transaction["booking_date"],
                                    "%Y-%m-%d"
                                ),
                                "amount": abs(amount),
                                "currency": transaction["transaction_amount"]["currency"],
                                "description": transaction.get("remittance_information_unstructured", ""),
                                "type": transaction_type,
                                "merchant_name": transaction.get("creditor_name") or transaction.get("debtor_name"),
                                "reference": transaction.get("remittance_information_unstructured"),
                                "status": "completed"
                            })
                        except Exception as e:
                            print(f"Erreur lors du traitement d'une transaction : {e}")
                            continue
                    
                    return formatted_transactions
            
            return []
            
        except Exception as e:
            print(f"Erreur lors de la récupération des transactions : {e}")
            return []
    
    async def get_balance(self, account_id: str) -> float:
        """
        Récupère le solde actuel d'un compte.
        """
        return await self._get_account_balance(account_id)
    
    async def disconnect(self) -> bool:
        """
        Ferme la connexion avec GoCardless.
        """
        try:
            if self._session:
                await self._session.close()
                self._session = None
            
            # Arrêter le serveur web
            await self._stop_web_server()
            
            return True
        except Exception as e:
            print(f"Erreur lors de la déconnexion : {e}")
            return False
    
    async def get_available_banks(self, country: str = "FR") -> List[Dict[str, str]]:
        """
        Récupère la liste des banques disponibles pour un pays donné.
        
        Args:
            country: Code pays à deux lettres (ISO 3166-1 alpha-2)
            
        Returns:
            List[Dict]: Liste des banques avec leur ID et nom
        """
        try:
            session = await self._get_session()
            
            async with session.get(
                f"{self._base_url}/institutions",
                params={"country": country}
            ) as response:
                if response.status == 200:
                    institutions_data = await response.json()
                    institutions = institutions_data.get("institutions", [])
                    
                    return [
                        {
                            "id": bank["id"],
                            "name": bank["name"],
                            "logo": bank.get("logo", ""),
                            "bic": bank.get("bic", [None])[0] if bank.get("bic") else None
                        }
                        for bank in institutions
                    ]
            
            return []
            
        except Exception as e:
            print(f"Erreur lors de la récupération des banques : {e}")
            return []
    
    async def get_agreements(self, institution_id: str) -> List[Dict[str, Any]]:
        """
        Récupère les accords disponibles pour une institution.
        """
        try:
            session = await self._get_session()
            
            async with session.get(
                f"{self._base_url}/agreements",
                params={"institution_id": institution_id}
            ) as response:
                if response.status == 200:
                    agreements_data = await response.json()
                    return agreements_data.get("agreements", [])
            
            return []
            
        except Exception as e:
            print(f"Erreur lors de la récupération des accords : {e}")
            return [] 
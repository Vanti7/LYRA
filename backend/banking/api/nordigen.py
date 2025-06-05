import os
from typing import List, Dict, Any, Optional
from datetime import datetime
import aiohttp
from nordigen import NordigenClient
from dotenv import load_dotenv
from .base import BankAPI

class NordigenAPI(BankAPI):
    """
    Implémentation de l'API bancaire utilisant Nordigen/GoCardless.
    """
    
    def __init__(self):
        load_dotenv()
        self._secret_id = os.getenv("NORDIGEN_SECRET_ID")
        self._secret_key = os.getenv("NORDIGEN_SECRET_KEY")
        self._client = NordigenClient(
            secret_id=self._secret_id,
            secret_key=self._secret_key
        )
        self._token = None
        self._requisition = None
        self._session = None
    
    async def connect(self, credentials: Dict[str, str]) -> bool:
        """
        Établit une connexion avec Nordigen.
        
        Args:
            credentials: {
                "institution_id": str,  # ID de la banque
                "agreement": bool,      # Accord de l'utilisateur
                "redirect_uri": str     # URI de redirection après auth
            }
        """
        try:
            # Obtention du token
            token_data = self._client.generate_token()
            self._token = token_data["access"]
            
            # Création d'une réquisition
            self._requisition = self._client.initialize_session(
                institution_id=credentials["institution_id"],
                redirect_uri=credentials["redirect_uri"],
                reference_id=datetime.now().strftime("%Y%m%d%H%M%S")
            )
            
            # Création de la session HTTP
            self._session = aiohttp.ClientSession()
            
            return True
            
        except Exception as e:
            print(f"Erreur lors de la connexion à Nordigen : {e}")
            return False
    
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Récupère la liste des comptes bancaires.
        """
        if not self._requisition:
            return []
            
        try:
            accounts = []
            requisition_data = self._client.get_requisition_by_id(
                self._requisition.requisition_id
            )
            
            for account_id in requisition_data["accounts"]:
                account = self._client.account_api(account_id)
                details = account.get_details()
                balances = account.get_balances()
                
                # Trouver le solde disponible
                available_balance = next(
                    (b for b in balances["balances"] if b["balanceType"] == "available"),
                    balances["balances"][0] if balances["balances"] else None
                )
                
                if available_balance:
                    accounts.append({
                        "id": account_id,
                        "name": details["account"].get("name", "Compte"),
                        "type": details["account"].get("cashAccountType", "").lower(),
                        "balance": float(available_balance["balanceAmount"]["amount"]),
                        "currency": available_balance["balanceAmount"]["currency"],
                        "bank_id": requisition_data["institution_id"],
                        "bank_name": "",  # À récupérer séparément si nécessaire
                        "last_update": datetime.now(),
                        "account_number": details["account"].get("cashAccountNumber"),
                        "iban": details["account"].get("iban"),
                        "bic": details["account"].get("bic")
                    })
            
            return accounts
            
        except Exception as e:
            print(f"Erreur lors de la récupération des comptes : {e}")
            return []
    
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
            account = self._client.account_api(account_id)
            transactions = account.get_transactions()
            
            # Conversion des transactions au format attendu
            formatted_transactions = []
            for transaction in transactions.get("transactions", {}).get("booked", []):
                try:
                    amount = float(transaction["transactionAmount"]["amount"])
                    transaction_type = "debit" if amount < 0 else "credit"
                    formatted_transactions.append({
                        "id": transaction.get("transactionId", ""),
                        "account_id": account_id,
                        "date": datetime.strptime(
                            transaction["bookingDate"],
                            "%Y-%m-%d"
                        ),
                        "amount": abs(amount),
                        "currency": transaction["transactionAmount"]["currency"],
                        "description": transaction.get("remittanceInformationUnstructured", ""),
                        "type": transaction_type,
                        "merchant_name": transaction.get("creditorName") or transaction.get("debtorName"),
                        "reference": transaction.get("remittanceInformationUnstructured"),
                        "status": "completed"
                    })
                except Exception as e:
                    print(f"Erreur lors du traitement d'une transaction : {e}")
                    continue
            
            return formatted_transactions
            
        except Exception as e:
            print(f"Erreur lors de la récupération des transactions : {e}")
            return []
    
    async def get_balance(self, account_id: str) -> float:
        """
        Récupère le solde actuel d'un compte.
        """
        try:
            account = self._client.account_api(account_id)
            balances = account.get_balances()
            
            # Trouver le solde disponible
            available_balance = next(
                (b for b in balances["balances"] if b["balanceType"] == "available"),
                balances["balances"][0] if balances["balances"] else None
            )
            
            if available_balance:
                return float(available_balance["balanceAmount"]["amount"])
            return 0.0
            
        except Exception as e:
            print(f"Erreur lors de la récupération du solde : {e}")
            return 0.0
    
    async def disconnect(self) -> bool:
        """
        Ferme la connexion avec Nordigen.
        """
        try:
            if self._session:
                await self._session.close()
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
            institutions = self._client.institution.get_institutions(country)
            return [
                {
                    "id": bank["id"],
                    "name": bank["name"],
                    "logo": bank.get("logo", ""),
                    "bic": bank.get("bic", [None])[0]
                }
                for bank in institutions
            ]
        except Exception as e:
            print(f"Erreur lors de la récupération des banques : {e}")
            return [] 
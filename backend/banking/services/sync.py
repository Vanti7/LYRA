import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from ..api.base import BankAPI
from ..models.account import BankAccount
from ..models.transaction import BankTransaction

class BankSyncService:
    """
    Service de synchronisation des données bancaires.
    Gère la synchronisation périodique des comptes et transactions.
    """
    
    def __init__(self, api: BankAPI):
        self.api = api
        self._sync_task: Optional[asyncio.Task] = None
        self._last_sync: Optional[datetime] = None
        self._sync_interval = timedelta(minutes=30)
        self._accounts: List[BankAccount] = []
        self._transactions: Dict[str, List[BankTransaction]] = {}
    
    async def start_sync(self, credentials: Dict[str, str]) -> bool:
        """
        Démarre la synchronisation périodique.
        
        Args:
            credentials: Informations d'authentification
            
        Returns:
            bool: True si la synchronisation a démarré avec succès
        """
        try:
            # Connexion à l'API
            if not await self.api.connect(credentials):
                return False
            
            # Démarrage de la tâche de synchronisation
            self._sync_task = asyncio.create_task(self._sync_loop())
            return True
            
        except Exception as e:
            print(f"Erreur lors du démarrage de la synchronisation : {e}")
            return False
    
    async def stop_sync(self) -> None:
        """
        Arrête la synchronisation périodique.
        """
        if self._sync_task:
            self._sync_task.cancel()
            try:
                await self._sync_task
            except asyncio.CancelledError:
                pass
            self._sync_task = None
        
        await self.api.disconnect()
    
    async def _sync_loop(self) -> None:
        """
        Boucle de synchronisation périodique.
        """
        while True:
            try:
                await self._sync_data()
                self._last_sync = datetime.now()
                await asyncio.sleep(self._sync_interval.total_seconds())
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Erreur lors de la synchronisation : {e}")
                await asyncio.sleep(60)  # Attendre 1 minute avant de réessayer
    
    async def _sync_data(self) -> None:
        """
        Synchronise les données bancaires.
        """
        # Synchronisation des comptes
        accounts_data = await self.api.get_accounts()
        self._accounts = [
            BankAccount(**account_data)
            for account_data in accounts_data
        ]
        
        # Synchronisation des transactions pour chaque compte
        for account in self._accounts:
            transactions_data = await self.api.get_transactions(
                account.id,
                start_date=datetime.now() - timedelta(days=90)  # 3 derniers mois
            )
            self._transactions[account.id] = [
                BankTransaction(**transaction_data)
                for transaction_data in transactions_data
            ]
    
    @property
    def accounts(self) -> List[BankAccount]:
        """
        Retourne la liste des comptes synchronisés.
        """
        return self._accounts
    
    def get_transactions(self, account_id: str) -> List[BankTransaction]:
        """
        Retourne la liste des transactions pour un compte donné.
        
        Args:
            account_id: Identifiant du compte
            
        Returns:
            List[BankTransaction]: Liste des transactions
        """
        return self._transactions.get(account_id, []) 
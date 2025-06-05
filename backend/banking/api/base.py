from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime

class BankAPI(ABC):
    """
    Classe de base abstraite pour l'API bancaire.
    Définit l'interface commune pour toutes les implémentations d'API bancaires.
    """

    @abstractmethod
    async def connect(self, credentials: Dict[str, str]) -> bool:
        """
        Établit une connexion avec la banque.
        
        Args:
            credentials: Dictionnaire contenant les informations d'authentification
            
        Returns:
            bool: True si la connexion est établie avec succès
        """
        pass

    @abstractmethod
    async def get_accounts(self) -> List[Dict[str, Any]]:
        """
        Récupère la liste des comptes bancaires.
        
        Returns:
            List[Dict]: Liste des comptes avec leurs informations
        """
        pass

    @abstractmethod
    async def get_transactions(
        self,
        account_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Récupère les transactions pour un compte donné.
        
        Args:
            account_id: Identifiant du compte
            start_date: Date de début (optionnelle)
            end_date: Date de fin (optionnelle)
            
        Returns:
            List[Dict]: Liste des transactions
        """
        pass

    @abstractmethod
    async def get_balance(self, account_id: str) -> float:
        """
        Récupère le solde actuel d'un compte.
        
        Args:
            account_id: Identifiant du compte
            
        Returns:
            float: Solde du compte
        """
        pass

    @abstractmethod
    async def disconnect(self) -> bool:
        """
        Ferme la connexion avec la banque.
        
        Returns:
            bool: True si la déconnexion est réussie
        """
        pass 
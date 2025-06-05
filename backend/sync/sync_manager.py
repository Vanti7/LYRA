from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import os
from ..security.encryption import DataEncryption

class SyncProtocol(ABC):
    """Interface abstraite pour les protocoles de synchronisation."""
    
    @abstractmethod
    async def push_data(self, data: Dict[str, str]) -> bool:
        """Envoie les données chiffrées vers le serveur de synchronisation."""
        pass
    
    @abstractmethod
    async def pull_data(self) -> Optional[Dict[str, str]]:
        """Récupère les données chiffrées depuis le serveur de synchronisation."""
        pass
    
    @abstractmethod
    async def get_last_sync_time(self) -> datetime:
        """Récupère la date de dernière synchronisation."""
        pass

class LocalFileSync(SyncProtocol):
    """Implémentation de synchronisation utilisant un fichier local (pour le développement)."""
    
    def __init__(self, sync_file: str = "sync_data.json"):
        self.sync_file = sync_file
    
    async def push_data(self, data: Dict[str, str]) -> bool:
        try:
            with open(self.sync_file, 'w') as f:
                json.dump({
                    "data": data,
                    "last_sync": datetime.now().isoformat()
                }, f)
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde : {e}")
            return False
    
    async def pull_data(self) -> Optional[Dict[str, str]]:
        try:
            if not os.path.exists(self.sync_file):
                return None
            with open(self.sync_file, 'r') as f:
                data = json.load(f)
                return data["data"]
        except Exception as e:
            print(f"Erreur lors de la lecture : {e}")
            return None
    
    async def get_last_sync_time(self) -> datetime:
        try:
            if not os.path.exists(self.sync_file):
                return datetime.min
            with open(self.sync_file, 'r') as f:
                data = json.load(f)
                return datetime.fromisoformat(data["last_sync"])
        except Exception:
            return datetime.min

class SyncManager:
    """
    Gestionnaire de synchronisation des données bancaires.
    Gère le chiffrement et la synchronisation des données entre les appareils.
    """
    
    def __init__(self, master_password: str, sync_protocol: SyncProtocol):
        """
        Initialise le gestionnaire de synchronisation.
        
        Args:
            master_password: Mot de passe maître pour le chiffrement
            sync_protocol: Protocole de synchronisation à utiliser
        """
        self._encryption = DataEncryption(master_password)
        self._sync_protocol = sync_protocol
    
    async def sync_bank_data(self, bank_data: Dict[str, Any]) -> bool:
        """
        Synchronise les données bancaires avec le serveur.
        
        Args:
            bank_data: Données bancaires à synchroniser
            
        Returns:
            bool: True si la synchronisation a réussi
        """
        try:
            # Chiffrement des données
            encrypted_data = self._encryption.encrypt_data(bank_data)
            
            # Envoi des données chiffrées
            success = await self._sync_protocol.push_data(encrypted_data)
            return success
        except Exception as e:
            print(f"Erreur lors de la synchronisation : {e}")
            return False
    
    async def get_synced_data(self) -> Optional[Dict[str, Any]]:
        """
        Récupère les données synchronisées depuis le serveur.
        
        Returns:
            Dict | None: Données bancaires déchiffrées ou None en cas d'erreur
        """
        try:
            encrypted_data = await self._sync_protocol.pull_data()
            if not encrypted_data:
                return None
                
            # Déchiffrement des données
            return self._encryption.decrypt_data(encrypted_data)
        except Exception as e:
            print(f"Erreur lors de la récupération des données : {e}")
            return None
    
    async def get_last_sync(self) -> datetime:
        """Retourne la date de dernière synchronisation."""
        return await self._sync_protocol.get_last_sync_time() 
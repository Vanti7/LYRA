from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import base64
import os
from typing import Dict, Any, Union
import json

class DataEncryption:
    """
    Gère le chiffrement et déchiffrement des données sensibles.
    Utilise AES-GCM pour le chiffrement et PBKDF2 pour la dérivation de clé.
    """
    
    def __init__(self, master_password: str):
        """
        Initialise le gestionnaire de chiffrement avec un mot de passe maître.
        
        Args:
            master_password: Mot de passe maître de l'utilisateur
        """
        self._salt = os.urandom(16)
        self._key = self._derive_key(master_password)
        self._aesgcm = AESGCM(self._key)
    
    def _derive_key(self, password: str) -> bytes:
        """
        Dérive une clé de chiffrement à partir du mot de passe.
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self._salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))
    
    def encrypt_data(self, data: Dict[str, Any]) -> Dict[str, str]:
        """
        Chiffre les données bancaires.
        
        Args:
            data: Données à chiffrer
            
        Returns:
            Dict contenant les données chiffrées et le nonce
        """
        nonce = os.urandom(12)
        data_bytes = json.dumps(data).encode()
        encrypted_data = self._aesgcm.encrypt(nonce, data_bytes, None)
        
        return {
            "encrypted_data": base64.b64encode(encrypted_data).decode('utf-8'),
            "nonce": base64.b64encode(nonce).decode('utf-8'),
            "salt": base64.b64encode(self._salt).decode('utf-8')
        }
    
    def decrypt_data(self, encrypted_data: Dict[str, str]) -> Dict[str, Any]:
        """
        Déchiffre les données bancaires.
        
        Args:
            encrypted_data: Données chiffrées avec nonce et salt
            
        Returns:
            Données déchiffrées
        """
        try:
            nonce = base64.b64decode(encrypted_data["nonce"])
            data = base64.b64decode(encrypted_data["encrypted_data"])
            decrypted_data = self._aesgcm.decrypt(nonce, data, None)
            return json.loads(decrypted_data.decode())
        except Exception as e:
            raise ValueError(f"Erreur lors du déchiffrement : {e}")
    
    @property
    def salt(self) -> bytes:
        """Retourne le salt utilisé pour la dérivation de clé."""
        return self._salt 
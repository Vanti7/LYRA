from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class BankAccount:
    """
    Modèle de données pour un compte bancaire.
    """
    id: str
    name: str
    type: str  # checking, savings, credit, etc.
    balance: float
    currency: str
    bank_id: str
    bank_name: str
    last_update: datetime
    account_number: Optional[str] = None
    iban: Optional[str] = None
    bic: Optional[str] = None
    
    @property
    def formatted_balance(self) -> str:
        """
        Retourne le solde formaté avec la devise.
        """
        return f"{self.balance:.2f} {self.currency}"
    
    @property
    def is_credit(self) -> bool:
        """
        Indique si le compte est un compte de crédit.
        """
        return self.type.lower() == "credit"
    
    @property
    def is_savings(self) -> bool:
        """
        Indique si le compte est un compte d'épargne.
        """
        return self.type.lower() == "savings" 
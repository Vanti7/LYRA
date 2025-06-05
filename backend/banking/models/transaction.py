from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class BankTransaction:
    """
    Modèle de données pour une transaction bancaire.
    """
    id: str
    account_id: str
    date: datetime
    amount: float
    currency: str
    description: str
    type: str  # debit ou credit
    category: Optional[str] = None
    merchant_name: Optional[str] = None
    merchant_category: Optional[str] = None
    reference: Optional[str] = None
    status: str = "completed"  # pending, completed, cancelled
    
    @property
    def formatted_amount(self) -> str:
        """
        Retourne le montant formaté avec la devise.
        """
        return f"{self.amount:.2f} {self.currency}"
    
    @property
    def is_debit(self) -> bool:
        """
        Indique si la transaction est un débit.
        """
        return self.type.lower() == "debit"
    
    @property
    def is_credit(self) -> bool:
        """
        Indique si la transaction est un crédit.
        """
        return self.type.lower() == "credit"
    
    @property
    def is_pending(self) -> bool:
        """
        Indique si la transaction est en attente.
        """
        return self.status.lower() == "pending" 
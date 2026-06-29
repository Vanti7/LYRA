"""Schémas Pydantic d'entrée/sortie de l'API LYRA.

Contrats stables entre le front React et le backend Python. Indépendants des
structures internes des services (qui manipulent des dicts SQLite).
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field

# Validation d'email volontairement légère (pas de dépendance email-validator) :
# présence d'un « local@domaine.tld » basique. La vérification réelle se fait à
# l'usage (lien de confirmation à venir si besoin).
_EMAIL_RE = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class RegisterIn(BaseModel):
    """Payload d'inscription."""

    email: str = Field(pattern=_EMAIL_RE, max_length=254)
    password: str = Field(min_length=8, max_length=128)
    display_name: Optional[str] = None


class LoginIn(BaseModel):
    """Payload de connexion."""

    email: str = Field(pattern=_EMAIL_RE, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class UserOut(BaseModel):
    """Utilisateur courant renvoyé par l'API."""

    id: int
    email: str
    display_name: Optional[str] = None


class TransactionIn(BaseModel):
    """Payload de création d'une transaction."""

    type: Literal["income", "expense"]
    label: str = Field(min_length=1)
    amount: float = Field(gt=0)
    category: str = Field(min_length=1)
    date: Optional[str] = None  # 'YYYY-MM-DD' ; défaut = aujourd'hui côté service


class TransactionOut(BaseModel):
    """Représentation d'une transaction renvoyée par l'API."""

    id: int
    date: str
    type: str
    label: str
    amount: float
    category: str
    subcategory: Optional[str] = None
    account: Optional[str] = None
    bank: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class TransactionCategoryIn(BaseModel):
    """Payload de recatégorisation d'une transaction."""

    category: str = Field(min_length=1)
    apply_to_all_same_label: bool = False


class RecategorizeResult(BaseModel):
    """Nombre de transactions mises à jour par une (re)catégorisation."""

    updated: int


class Summary(BaseModel):
    """Synthèse financière (revenus, dépenses, solde, épargne)."""

    total_income: float
    total_expenses: float
    balance: float
    total_savings: float


class Savings(BaseModel):
    """État de l'épargne."""

    amount: float
    target_amount: Optional[float] = None
    description: Optional[str] = None


class Bank(BaseModel):
    """Établissement bancaire disponible via GoCardless."""

    id: str
    name: str
    logo: Optional[str] = None
    bic: Optional[str] = None


class CategoryAmount(BaseModel):
    """Montant agrégé pour une catégorie (donut des dépenses)."""

    category: str
    total: float


class MonthlyFlow(BaseModel):
    """Revenus et dépenses d'un mois ('YYYY-MM') pour l'histogramme."""

    month: str
    income: float
    expense: float


class CategoryIn(BaseModel):
    """Payload de création/modification d'une catégorie."""

    name: str = Field(min_length=1)
    type: Literal["revenu", "depense"]


class Category(BaseModel):
    """Catégorie (revenu/dépense)."""

    id: int
    name: str
    type: str


class Account(BaseModel):
    """Compte agrégé (dérivé des transactions)."""

    account: str
    name: str
    bank: str
    balance: float
    transaction_count: int
    last_date: Optional[str] = None


class AccountsOverview(BaseModel):
    """Vue patrimoine : total agrégé + comptes."""

    total_balance: float
    accounts: list[Account]


class ImportSource(BaseModel):
    """Banque/format supporté par l'import."""

    source: str
    bank: str
    needs_validation: bool


class BudgetItem(BaseModel):
    """Modèle d'enveloppe d'une catégorie (montant + report + récurrence)."""

    category: str
    amount: float
    rollover: bool = True
    recurring: bool = False


class BudgetIn(BaseModel):
    """Payload de définition d'un modèle de budget."""

    amount: float = Field(gt=0)
    rollover: Optional[bool] = None


class RolloverIn(BaseModel):
    """Payload d'activation/désactivation du report d'une catégorie."""

    enabled: bool


class RecurringIn(BaseModel):
    """Payload d'activation/désactivation de la récurrence d'une catégorie."""

    enabled: bool


class AssignmentIn(BaseModel):
    """Payload d'assignation mensuelle (montant pour un mois 'YYYY-MM')."""

    amount: float = Field(ge=0)


class AssignmentItem(BaseModel):
    """Assignation d'une catégorie pour un mois."""

    category: str
    amount: float


class BudgetReportRow(BaseModel):
    """Ligne d'enveloppe dans le report mensuel."""

    category: str
    carryover: float
    assigned: float
    spent: float
    available: float
    rollover: bool
    recurring: bool = False
    template: Optional[float] = None


class BudgetReport(BaseModel):
    """Vue budgétaire d'un mois avec report cumulé des enveloppes."""

    month: str
    income: float
    assigned: float
    spent: float
    to_assign: float
    rest_to_live: float
    income_shift_day: int
    categories: list[BudgetReportRow]


class BudgetSettings(BaseModel):
    """Réglages du budget."""

    income_shift_day: int = Field(ge=0, le=28)


class BudgetSettingsIn(BaseModel):
    """Payload de mise à jour des réglages du budget."""

    income_shift_day: int = Field(ge=0, le=28)


class ImportResult(BaseModel):
    """Synthèse d'un import de relevé."""

    file: str
    source: str
    rows_read: int
    imported: int
    skipped_duplicates: int
    skipped_invalid: int
    uncategorized: int

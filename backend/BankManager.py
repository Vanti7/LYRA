import asyncio
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QAbstractListModel, Qt
from PyQt6.QtQml import QQmlListProperty
from backend.banking.api.gocardless import GoCardlessAPI
from backend.banking.models.account import BankAccount
from backend.banking.models.transaction import BankTransaction

class BankAccountsModel(QAbstractListModel):
    """Modèle QML pour la liste des comptes bancaires."""
    
    # Rôles pour QML
    NAME_ROLE = Qt.ItemDataRole.UserRole + 1
    TYPE_ROLE = Qt.ItemDataRole.UserRole + 2
    BALANCE_ROLE = Qt.ItemDataRole.UserRole + 3
    CURRENCY_ROLE = Qt.ItemDataRole.UserRole + 4
    ACCOUNT_NUMBER_ROLE = Qt.ItemDataRole.UserRole + 5
    IBAN_ROLE = Qt.ItemDataRole.UserRole + 6
    BIC_ROLE = Qt.ItemDataRole.UserRole + 7
    
    def __init__(self):
        super().__init__()
        self._accounts = []
        self._roles = {
            Qt.ItemDataRole.DisplayRole: b'name',
            self.NAME_ROLE: b'name',
            self.TYPE_ROLE: b'type',
            self.BALANCE_ROLE: b'balance',
            self.CURRENCY_ROLE: b'currency',
            self.ACCOUNT_NUMBER_ROLE: b'account_number',
            self.IBAN_ROLE: b'iban',
            self.BIC_ROLE: b'bic'
        }
    
    def roleNames(self):
        return self._roles
    
    def rowCount(self, parent=None):
        return len(self._accounts)
    
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._accounts):
            return None
        
        account = self._accounts[index.row()]
        
        if role == Qt.ItemDataRole.DisplayRole or role == self.NAME_ROLE:
            return account.get('name', 'Compte')
        elif role == self.TYPE_ROLE:
            return account.get('type', '')
        elif role == self.BALANCE_ROLE:
            return account.get('balance', 0.0)
        elif role == self.CURRENCY_ROLE:
            return account.get('currency', 'EUR')
        elif role == self.ACCOUNT_NUMBER_ROLE:
            return account.get('account_number', '')
        elif role == self.IBAN_ROLE:
            return account.get('iban', '')
        elif role == self.BIC_ROLE:
            return account.get('bic', '')
        
        return None
    
    def refresh_data(self, accounts: List[Dict[str, Any]]):
        """Met à jour les données du modèle."""
        self.beginResetModel()
        self._accounts = accounts
        self.endResetModel()

class BankTransactionsModel(QAbstractListModel):
    """Modèle QML pour la liste des transactions bancaires."""
    
    # Rôles pour QML
    ID_ROLE = Qt.ItemDataRole.UserRole + 1
    DATE_ROLE = Qt.ItemDataRole.UserRole + 2
    AMOUNT_ROLE = Qt.ItemDataRole.UserRole + 3
    CURRENCY_ROLE = Qt.ItemDataRole.UserRole + 4
    DESCRIPTION_ROLE = Qt.ItemDataRole.UserRole + 5
    TYPE_ROLE = Qt.ItemDataRole.UserRole + 6
    MERCHANT_ROLE = Qt.ItemDataRole.UserRole + 7
    STATUS_ROLE = Qt.ItemDataRole.UserRole + 8
    
    def __init__(self):
        super().__init__()
        self._transactions = []
        self._roles = {
            Qt.ItemDataRole.DisplayRole: b'description',
            self.ID_ROLE: b'id',
            self.DATE_ROLE: b'date',
            self.AMOUNT_ROLE: b'amount',
            self.CURRENCY_ROLE: b'currency',
            self.DESCRIPTION_ROLE: b'description',
            self.TYPE_ROLE: b'type',
            self.MERCHANT_ROLE: b'merchant_name',
            self.STATUS_ROLE: b'status'
        }
    
    def roleNames(self):
        return self._roles
    
    def rowCount(self, parent=None):
        return len(self._transactions)
    
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self._transactions):
            return None
        
        transaction = self._transactions[index.row()]
        
        if role == Qt.ItemDataRole.DisplayRole or role == self.DESCRIPTION_ROLE:
            return transaction.get('description', '')
        elif role == self.ID_ROLE:
            return transaction.get('id', '')
        elif role == self.DATE_ROLE:
            date = transaction.get('date')
            if isinstance(date, datetime):
                return date.strftime('%Y-%m-%d')
            return str(date) if date else ''
        elif role == self.AMOUNT_ROLE:
            return transaction.get('amount', 0.0)
        elif role == self.CURRENCY_ROLE:
            return transaction.get('currency', 'EUR')
        elif role == self.TYPE_ROLE:
            return transaction.get('type', '')
        elif role == self.MERCHANT_ROLE:
            return transaction.get('merchant_name', '')
        elif role == self.STATUS_ROLE:
            return transaction.get('status', '')
        
        return None
    
    def refresh_data(self, transactions: List[Dict[str, Any]]):
        """Met à jour les données du modèle."""
        self.beginResetModel()
        self._transactions = transactions
        self.endResetModel()

class BankManager(QObject):
    """Gestionnaire bancaire exposé à QML."""
    
    # Signaux
    connectionStatusChanged = pyqtSignal()
    accountsChanged = pyqtSignal()
    transactionsChanged = pyqtSignal()
    availableBanksChanged = pyqtSignal()
    errorOccurred = pyqtSignal(str)
    bankSelectionChanged = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._api = GoCardlessAPI()
        self._is_connected = False
        self._selected_bank = None
        self._accounts = []
        self._transactions = []
        self._available_banks = []
        self._loop = None
        
        # Modèles QML
        self._accounts_model = BankAccountsModel()
        self._transactions_model = BankTransactionsModel()
    
    # Propriétés exposées à QML
    @pyqtProperty(bool, notify=connectionStatusChanged)
    def isConnected(self):
        return self._is_connected
    
    @pyqtProperty('QVariant', constant=True)
    def accountsModel(self):
        return self._accounts_model
    
    @pyqtProperty('QVariant', constant=True)
    def transactionsModel(self):
        return self._transactions_model
    
    @pyqtProperty('QVariant', notify=availableBanksChanged)
    def availableBanks(self):
        return self._available_banks
    
    @pyqtProperty(str, notify=bankSelectionChanged)
    def selectedBankName(self):
        return self._selected_bank.get('name', '') if self._selected_bank else ''
    
    # Méthodes exposées à QML
    @pyqtSlot(str)
    def loadBanks(self, country: str):
        """Charge la liste des banques disponibles pour un pays depuis GoCardless uniquement."""
        try:
            # Mapper les noms de pays vers les codes ISO
            country_codes = {
                "France": "FR",
                "Allemagne": "DE", 
                "Espagne": "ES",
                "Italie": "IT",
                "Pays-Bas": "NL",
                "Belgique": "BE",
                "Autriche": "AT",
                "Finlande": "FI",
                "Norvège": "NO",
                "Suède": "SE",
                "Danemark": "DK",
                "Portugal": "PT",
                "Pologne": "PL",
                "République Tchèque": "CZ",
                "Hongrie": "HU",
                "Slovaquie": "SK",
                "Slovénie": "SI",
                "Estonie": "EE",
                "Lettonie": "LV",
                "Lituanie": "LT",
                "Malte": "MT",
                "Chypre": "CY",
                "Luxembourg": "LU",
                "Irlande": "IE",
                "Royaume-Uni": "GB"
            }
            
            country_code = country_codes.get(country, "FR")
            
            # Créer une nouvelle boucle d'événements si nécessaire
            if not self._loop:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)
            
            # Charger les banques via l'API GoCardless uniquement
            async def load_banks_async():
                banks = await self._api.get_available_banks(country_code)
                return banks
            
            banks = self._loop.run_until_complete(load_banks_async())
            
            if banks and len(banks) > 0:
                self._available_banks = banks
                print(f"Banques GoCardless chargées pour {country}: {len(self._available_banks)} banques")
                print(f"Premières banques: {[bank['name'] for bank in banks[:5]]}")
            else:
                # Si aucune banque trouvée, afficher un message d'erreur
                print(f"Aucune banque GoCardless trouvée pour {country}")
                self._available_banks = []
                self.errorOccurred.emit(f"Aucune banque disponible pour {country} via GoCardless")
            
            self.availableBanksChanged.emit()
            
        except Exception as e:
            print(f"Erreur lors du chargement des banques GoCardless: {e}")
            self.errorOccurred.emit(f"Erreur lors du chargement des banques: {e}")
            self._available_banks = []
            self.availableBanksChanged.emit()
    
    @pyqtSlot(str)
    def selectBank(self, bank_name: str):
        """Sélectionne une banque."""
        self._selected_bank = next(
            (bank for bank in self._available_banks if bank["name"] == bank_name),
            None
        )
        print(f"Banque sélectionnée: {bank_name}")
        self.bankSelectionChanged.emit()
    
    @pyqtSlot()
    def connectToBank(self):
        """Se connecte à la banque sélectionnée via GoCardless uniquement."""
        if not self._selected_bank:
            self.errorOccurred.emit("Aucune banque sélectionnée")
            return
        
        try:
            print(f"Tentative de connexion à {self._selected_bank['name']} via GoCardless...")
            
            # Créer une nouvelle boucle d'événements si nécessaire
            if not self._loop:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)
            
            async def connect_async():
                # Vérifier si le token GoCardless est configuré
                if not os.getenv("GOCARDLESS_ACCESS_TOKEN"):
                    print("Token GoCardless non configuré")
                    return False
                
                # Connexion via GoCardless avec interface web
                credentials = {
                    "institution_id": self._selected_bank["id"],
                    "bank_name": self._selected_bank["name"],
                    "redirect_uri": "http://localhost:8080/callback",
                    "agreement": True
                }
                
                return await self._api.connect(credentials)
            
            # Tenter la connexion réelle avec interface web
            connected = self._loop.run_until_complete(connect_async())
            
            if connected:
                self._is_connected = True
                self.connectionStatusChanged.emit()
                print(f"Connexion réussie à {self._selected_bank['name']} via GoCardless")
                
                # Charger les comptes réels
                self.syncAccounts()
            else:
                # Échec de connexion
                print("Connexion GoCardless échouée")
                self.errorOccurred.emit("Échec de la connexion à la banque via GoCardless")
            
        except Exception as e:
            print(f"Erreur lors de la connexion: {e}")
            self.errorOccurred.emit(f"Erreur lors de la connexion: {e}")
    
    @pyqtSlot()
    def syncAccounts(self):
        """Synchronise les comptes bancaires via GoCardless uniquement."""
        if not self._is_connected:
            self.errorOccurred.emit("Non connecté à une banque")
            return
        
        try:
            print("Synchronisation des comptes via GoCardless...")
            
            if not self._loop:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)
            
            async def sync_accounts_async():
                # Vérifier si le token GoCardless est configuré
                if not os.getenv("GOCARDLESS_ACCESS_TOKEN"):
                    print("Token GoCardless non configuré")
                    return []
            
                # Récupérer les comptes via GoCardless
                accounts = await self._api.get_accounts()
                return accounts
            
            accounts = self._loop.run_until_complete(sync_accounts_async())
            
            if accounts:
                self._accounts = accounts
                self._accounts_model.refresh_data(self._accounts)
                self.accountsChanged.emit()
                print(f"Synchronisation GoCardless terminée: {len(self._accounts)} comptes")
            else:
                print("Aucun compte trouvé via GoCardless")
                self.errorOccurred.emit("Aucun compte trouvé via GoCardless")
            
        except Exception as e:
            print(f"Erreur lors de la synchronisation: {e}")
            self.errorOccurred.emit(f"Erreur lors de la synchronisation: {e}")
    
    @pyqtSlot()
    def importTransactions(self):
        """Importe les transactions bancaires via GoCardless uniquement."""
        if not self._is_connected:
            self.errorOccurred.emit("Non connecté à une banque")
            return
        
        try:
            print("Import des transactions via GoCardless...")
            
            if not self._loop:
                self._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self._loop)
            
            async def import_transactions_async():
                # Vérifier si le token GoCardless est configuré
                if not os.getenv("GOCARDLESS_ACCESS_TOKEN"):
                    print("Token GoCardless non configuré")
                    return []
            
                # Récupérer les transactions pour chaque compte
                all_transactions = []
                for account in self._accounts:
                    transactions = await self._api.get_transactions(
                        account["id"],
                        start_date=datetime.now().replace(day=1)  # Depuis le début du mois
                    )
                    all_transactions.extend(transactions)
                
                return all_transactions
            
            transactions = self._loop.run_until_complete(import_transactions_async())
            
            if transactions:
                self._transactions = transactions
                self._transactions_model.refresh_data(self._transactions)
                self.transactionsChanged.emit()
                print(f"Import GoCardless terminé: {len(self._transactions)} transactions")
            else:
                print("Aucune transaction trouvée via GoCardless")
                self.errorOccurred.emit("Aucune transaction trouvée via GoCardless")
            
        except Exception as e:
            print(f"Erreur lors de l'import: {e}")
            self.errorOccurred.emit(f"Erreur lors de l'import: {e}") 
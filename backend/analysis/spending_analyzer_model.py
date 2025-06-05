from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, pyqtProperty, QVariant
from .spending_analyzer import SpendingAnalyzer

class SpendingAnalyzerModel(QObject):
    """Modèle pour exposer l'analyseur de dépenses à QML."""
    
    anomaliesChanged = pyqtSignal()
    trendsChanged = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        print("SpendingAnalyzerModel: Initialisation...")
        self._analyzer = SpendingAnalyzer()
        self._anomalies = []
        self._trends = {}
        self.refresh_data()
        
    def refresh_data(self):
        """Rafraîchit toutes les données d'analyse."""
        print("\nSpendingAnalyzerModel: Rafraîchissement des données...")
        
        # Détecter les anomalies
        try:
            print("\nSpendingAnalyzerModel: Détection des anomalies...")
            self._anomalies = self._analyzer.detect_anomalies()
            print(f"SpendingAnalyzerModel: {len(self._anomalies)} anomalies détectées")
            for anomaly in self._anomalies:
                print(f"  - {anomaly['category']}: {anomaly['amount']:.2f}€ ({anomaly['type']}, z-score: {anomaly['z_score']:.2f})")
                print(f"    Label: {anomaly['label']}")
                print(f"    Date: {anomaly['date']}")
                print(f"    Plage habituelle: {anomaly['usual_range']}€")
            self.anomaliesChanged.emit()
        except Exception as e:
            print(f"SpendingAnalyzerModel: Erreur lors de la détection des anomalies: {e}")
            self._anomalies = []
        
        # Analyser les tendances
        try:
            print("\nSpendingAnalyzerModel: Analyse des tendances...")
            self._trends = self._analyzer.get_monthly_category_trends()
            print(f"SpendingAnalyzerModel: Tendances analysées pour {len(self._trends)} catégories")
            for category, trend in self._trends.items():
                print(f"\n  Catégorie: {category}")
                print(f"  - Tendance: {trend['trend']}")
                print(f"  - Pente: {trend['slope']:.2f}€/mois")
                print(f"  - R²: {trend['r_squared']:.2f}")
                print("  - Données mensuelles:")
                for month_data in trend['data']:
                    print(f"    * {month_data['month']}: {month_data['total']:.2f}€")
            self.trendsChanged.emit()
        except Exception as e:
            print(f"SpendingAnalyzerModel: Erreur lors de l'analyse des tendances: {e}")
            import traceback
            traceback.print_exc()
            self._trends = {}
    
    @pyqtProperty(QVariant, notify=anomaliesChanged)
    def anomalies(self):
        """Retourne la liste des anomalies détectées."""
        return self._anomalies
    
    @pyqtProperty(QVariant, notify=trendsChanged)
    def trends(self):
        """Retourne les tendances par catégorie."""
        return self._trends
    
    @pyqtSlot(str, result=QVariant)
    def get_category_stats(self, category):
        """Retourne les statistiques pour une catégorie donnée."""
        try:
            print(f"\nSpendingAnalyzerModel: Calcul des statistiques pour {category}...")
            stats = self._analyzer.get_category_stats(category)
            if stats:
                print(f"SpendingAnalyzerModel: Statistiques pour {category}:")
                print(f"  - Moyenne: {stats['mean']:.2f}€")
                print(f"  - Écart-type: {stats['std']:.2f}€")
                print(f"  - Médiane: {stats['median']:.2f}€")
                print(f"  - Min/Max: {stats['min']:.2f}€ / {stats['max']:.2f}€")
                print(f"  - Nombre de transactions: {stats['count']}")
            else:
                print(f"SpendingAnalyzerModel: Pas de données pour {category}")
            return stats
        except Exception as e:
            print(f"SpendingAnalyzerModel: Erreur lors du calcul des statistiques pour {category}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @pyqtSlot()
    def refresh(self):
        """Rafraîchit toutes les analyses."""
        print("\nSpendingAnalyzerModel: Rafraîchissement demandé...")
        self.refresh_data() 
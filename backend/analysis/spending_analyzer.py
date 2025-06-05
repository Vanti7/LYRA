from datetime import datetime, timedelta
import sqlite3
import numpy as np
from scipy import stats

class SpendingAnalyzer:
    """Classe pour analyser les dépenses et détecter les anomalies."""
    
    def __init__(self, db_path='budget.db'):
        self.db_path = db_path
        
    def get_category_stats(self, category, months_back=6):
        """Calcule les statistiques pour une catégorie sur les derniers mois."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Calculer la date limite
            cutoff_date = (datetime.now() - timedelta(days=30 * months_back)).strftime('%Y-%m-%d')
            
            # Récupérer toutes les dépenses de la catégorie
            cursor.execute("""
                SELECT amount, date
                FROM transactions
                WHERE category = ? 
                AND type = 'expense'
                AND date >= ?
                ORDER BY date
            """, (category, cutoff_date))
            
            transactions = cursor.fetchall()
            
            if not transactions:
                return None
                
            amounts = [t[0] for t in transactions]
            
            # Calculer les statistiques de base
            stats_data = {
                'mean': np.mean(amounts),
                'std': np.std(amounts),
                'median': np.median(amounts),
                'min': min(amounts),
                'max': max(amounts),
                'count': len(amounts)
            }
            
            return stats_data
            
        finally:
            conn.close()
    
    def detect_anomalies(self, z_threshold=2.0):
        """Détecte les anomalies dans les dépenses par catégorie.
        
        Args:
            z_threshold: Le seuil du score Z au-delà duquel une dépense est considérée comme anormale.
            
        Returns:
            Une liste de dictionnaires contenant les anomalies détectées.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Récupérer toutes les catégories de dépenses
            cursor.execute("""
                SELECT DISTINCT category 
                FROM transactions 
                WHERE type = 'expense'
            """)
            categories = [row[0] for row in cursor.fetchall()]
            
            anomalies = []
            
            for category in categories:
                # Obtenir les statistiques de la catégorie
                cat_stats = self.get_category_stats(category)
                if not cat_stats or cat_stats['count'] < 5:  # Ignorer si pas assez de données
                    continue
                
                # Récupérer les transactions récentes
                cursor.execute("""
                    SELECT id, date, amount, label
                    FROM transactions
                    WHERE category = ? 
                    AND type = 'expense'
                    AND date >= date('now', '-30 days')
                    ORDER BY date DESC
                """, (category,))
                
                recent_transactions = cursor.fetchall()
                
                for trans_id, date, amount, label in recent_transactions:
                    # Calculer le score Z
                    z_score = (amount - cat_stats['mean']) / cat_stats['std'] if cat_stats['std'] > 0 else 0
                    
                    # Si le score Z dépasse le seuil
                    if abs(z_score) > z_threshold:
                        anomalies.append({
                            'transaction_id': trans_id,
                            'category': category,
                            'date': date,
                            'amount': amount,
                            'label': label,
                            'z_score': z_score,
                            'usual_range': f"{cat_stats['mean'] - cat_stats['std']:.2f} - {cat_stats['mean'] + cat_stats['std']:.2f}",
                            'category_avg': cat_stats['mean'],
                            'type': 'high' if z_score > 0 else 'low'
                        })
            
            return anomalies
            
        finally:
            conn.close()
    
    def get_monthly_category_trends(self, months_back=6):
        """Analyse les tendances mensuelles par catégorie."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cutoff_date = (datetime.now() - timedelta(days=30 * months_back)).strftime('%Y-%m-%d')
            
            # Récupérer les données mensuelles par catégorie
            cursor.execute("""
                SELECT 
                    category,
                    strftime('%Y-%m', date) as month,
                    SUM(amount) as total
                FROM transactions
                WHERE type = 'expense'
                AND date >= ?
                GROUP BY category, month
                ORDER BY category, month
            """, (cutoff_date,))
            
            rows = cursor.fetchall()
            
            # Organiser les données par catégorie
            category_data = {}
            for category, month, total in rows:
                if category not in category_data:
                    category_data[category] = {'months': [], 'totals': [], 'data': []}
                category_data[category]['months'].append(month)
                category_data[category]['totals'].append(total)
                category_data[category]['data'].append({'month': month, 'total': total})
            
            # Calculer la tendance pour chaque catégorie
            trends = {}
            for category, data in category_data.items():
                if len(data['totals']) > 1:
                    # Créer un tableau d'indices pour la régression
                    x = np.arange(len(data['totals']))
                    # Calculer la régression linéaire
                    slope, intercept, r_value, p_value, std_err = stats.linregress(x, data['totals'])
                    
                    trends[category] = {
                        'data': data['data'],
                        'slope': slope,
                        'r_squared': r_value ** 2,
                        'trend': 'increasing' if slope > 0 else 'decreasing'
                    }
            
            return trends
            
        finally:
            conn.close() 
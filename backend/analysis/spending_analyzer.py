from datetime import datetime, timedelta
import re
import sqlite3
import numpy as np
# NB : scipy n'est importé qu'à la demande dans get_monthly_category_trends()
# pour ne pas imposer cette dépendance à l'import et à la démo CLI.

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
            
            # scipy n'est requis que pour la régression de tendance ; import local.
            from scipy import stats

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

    # =======================================================================
    # Détecteurs pour l'analyse des relevés importés (Boursorama)
    #
    # Ces méthodes s'appuient sur les colonnes ajoutées à l'import :
    # `merchant` (marchand) et `balance` (solde après opération).
    # Convention du repo : les montants des dépenses sont stockés POSITIFS,
    # la colonne `type` valant 'expense'.
    # =======================================================================

    # Motifs des frais bancaires (alignés sur rules.yaml).
    _PATTERN_FRAIS_IMPAYE = "FRAIS PRLV IMP|PRLV IMP|FRAIS .*IMPAYE|FRAIS DE REJET|REJET DE PRELEVEMENT"
    _PATTERN_AGIOS = "AGIOS|INTERETS DEBITEURS|INT DEBITEURS|COMMISSION INTERVENTION"

    def detect_recurrences(self, min_months=3, cv_threshold=0.15):
        """Détecte les dépenses récurrentes : même marchand présent sur au moins
        `min_months` mois distincts, avec un montant stable.

        La stabilité est mesurée par le coefficient de variation (écart-type /
        moyenne) : <= `cv_threshold` => montant jugé stable.

        Returns:
            Liste de dicts triés par montant moyen décroissant :
            {merchant, occurrences, months, avg_amount, median_amount, std,
             cv, total, is_stable}.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT merchant, date, amount
                FROM transactions
                WHERE type = 'expense'
                AND merchant IS NOT NULL
                AND TRIM(merchant) != ''
            """)

            # Regrouper les opérations par marchand.
            par_marchand = {}
            for merchant, date, amount in cursor.fetchall():
                entree = par_marchand.setdefault(merchant, {'amounts': [], 'months': set()})
                entree['amounts'].append(amount)
                entree['months'].add(date[:7])  # 'YYYY-MM'

            recurrences = []
            for merchant, data in par_marchand.items():
                nb_mois = len(data['months'])
                if nb_mois < min_months:
                    continue

                amounts = np.array(data['amounts'])
                moyenne = float(np.mean(amounts))
                ecart_type = float(np.std(amounts))
                cv = ecart_type / moyenne if moyenne > 0 else float('inf')

                recurrences.append({
                    'merchant': merchant,
                    'occurrences': len(amounts),
                    'months': nb_mois,
                    'avg_amount': moyenne,
                    'median_amount': float(np.median(amounts)),
                    'std': ecart_type,
                    'cv': cv,
                    'total': float(np.sum(amounts)),
                    'is_stable': cv <= cv_threshold,
                })

            recurrences.sort(key=lambda r: r['avg_amount'], reverse=True)
            return recurrences

        finally:
            conn.close()

    def detect_bank_fees(self):
        """Repère les frais bancaires (frais d'impayés et agios/intérêts
        débiteurs) et les agrège par mois. C'est l'alerte prioritaire.

        La détection se fait sur le libellé (robuste même si la catégorisation
        n'a pas tourné) ET sur la catégorie 'Frais bancaires'.

        Returns:
            dict {
              'by_month': { 'YYYY-MM': {'impaye_count', 'impaye_total',
                                        'agios_total', 'total'} },
              'total_impaye_count': int,
              'total_impaye_amount': float,
              'total_agios_amount': float,
              'grand_total': float,
            }
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.create_function("REGEXP", 2, _regexp)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT date, label, amount
                FROM transactions
                WHERE type = 'expense'
                AND (
                    label REGEXP ?
                    OR label REGEXP ?
                    OR category = 'Frais bancaires'
                )
            """, (self._PATTERN_FRAIS_IMPAYE, self._PATTERN_AGIOS))

            by_month = {}
            total_impaye_count = 0
            total_impaye_amount = 0.0
            total_agios_amount = 0.0
            total_autres_amount = 0.0

            for date, label, amount in cursor.fetchall():
                mois = date[:7]
                bloc = by_month.setdefault(mois, {
                    'impaye_count': 0, 'impaye_total': 0.0,
                    'agios_total': 0.0, 'autres_total': 0.0, 'total': 0.0,
                })
                label_up = (label or '').upper()
                est_impaye = bool(re.search(self._PATTERN_FRAIS_IMPAYE, label_up))
                est_agios = bool(re.search(self._PATTERN_AGIOS, label_up))

                if est_impaye:
                    bloc['impaye_count'] += 1
                    bloc['impaye_total'] += amount
                    total_impaye_count += 1
                    total_impaye_amount += amount
                elif est_agios:
                    bloc['agios_total'] += amount
                    total_agios_amount += amount
                else:
                    # Catégorisé 'Frais bancaires' sans motif d'impayé ni d'agios
                    # (ex. frais divers) : bucket "autres", sans gonfler les impayés.
                    bloc['autres_total'] += amount
                    total_autres_amount += amount

                bloc['total'] += amount

            return {
                'by_month': dict(sorted(by_month.items())),
                'total_impaye_count': total_impaye_count,
                'total_impaye_amount': total_impaye_amount,
                'total_agios_amount': total_agios_amount,
                'total_autres_amount': total_autres_amount,
                'grand_total': total_impaye_amount + total_agios_amount + total_autres_amount,
            }

        finally:
            conn.close()

    def detect_overdraft(self):
        """Détecte les périodes de découvert (solde < 0).

        Parcourt les transactions par ordre chronologique et regroupe les
        opérations consécutives dont le solde est négatif en "épisodes".

        Returns:
            Liste de dicts : {start, end, min_balance, operations}.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT date, balance
                FROM transactions
                WHERE balance IS NOT NULL
                ORDER BY date ASC, id ASC
            """)

            episodes = []
            episode_courant = None
            for date, balance in cursor.fetchall():
                if balance < 0:
                    if episode_courant is None:
                        episode_courant = {
                            'start': date, 'end': date,
                            'min_balance': balance, 'operations': 1,
                        }
                    else:
                        episode_courant['end'] = date
                        episode_courant['min_balance'] = min(
                            episode_courant['min_balance'], balance)
                        episode_courant['operations'] += 1
                else:
                    if episode_courant is not None:
                        episodes.append(episode_courant)
                        episode_courant = None

            if episode_courant is not None:
                episodes.append(episode_courant)

            return episodes

        finally:
            conn.close()

    def detect_spikes(self, threshold=2.5, min_occurrences=3):
        """Détecte les pics : une opération d'un poste récurrent dont le montant
        dépasse `médiane * threshold` (typiquement une régularisation annuelle).

        Le "poste" est le marchand s'il est renseigné, sinon la catégorie.

        Returns:
            Liste de dicts triés par ratio décroissant :
            {poste, date, label, amount, median, ratio}.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, date, label,
                       COALESCE(NULLIF(TRIM(merchant), ''), category) AS poste,
                       amount
                FROM transactions
                WHERE type = 'expense'
            """)

            # Regrouper les montants par poste pour calculer la médiane.
            postes = {}
            for trans_id, date, label, poste, amount in cursor.fetchall():
                if poste is None:
                    continue
                postes.setdefault(poste, []).append(
                    (trans_id, date, label, amount))

            spikes = []
            for poste, ops in postes.items():
                if len(ops) < min_occurrences:
                    continue
                amounts = np.array([o[3] for o in ops])
                mediane = float(np.median(amounts))
                if mediane <= 0:
                    continue
                for trans_id, date, label, amount in ops:
                    ratio = amount / mediane
                    if ratio > threshold:
                        spikes.append({
                            'poste': poste,
                            'date': date,
                            'label': label,
                            'amount': amount,
                            'median': mediane,
                            'ratio': ratio,
                        })

            spikes.sort(key=lambda s: s['ratio'], reverse=True)
            return spikes

        finally:
            conn.close()


def _regexp(pattern, value):
    """Fonction REGEXP pour SQLite (insensible à la casse)."""
    if value is None:
        return False
    return re.search(pattern, value, re.IGNORECASE) is not None
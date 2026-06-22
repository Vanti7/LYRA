#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Démo CLI de l'import + analyse d'un relevé Boursorama.

Importe un export (XLSX/CSV), applique les règles de catégorisation puis lance
les détecteurs et affiche une synthèse : flux mensuel, répartition
fixe/variable/optimisable, top postes, récurrences, frais bancaires (alerte
prioritaire), découverts et pics.

Usage :
    python scripts/demo_import.py chemin/vers/export.xlsx
    python scripts/demo_import.py export.csv --db budget.db
    python scripts/demo_import.py export.csv --fresh   # base temporaire jetable
"""

import argparse
import os
import sqlite3
import sys
import tempfile

# Permet de lancer le script directement depuis n'importe où.
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RACINE not in sys.path:
    sys.path.insert(0, RACINE)

from backend.categorization.rules_engine import RulesEngine
from backend.importers import statement_importer as si
from backend.analysis.spending_analyzer import SpendingAnalyzer


def _euros(montant):
    """Formate un montant en euros, séparateur de milliers à l'espace."""
    return f"{montant:,.2f} EUR".replace(",", " ")


def _titre(texte):
    print()
    print("=" * 64)
    print(texte)
    print("=" * 64)


def afficher_resume_import(resume):
    _titre("IMPORT")
    print(f"Fichier             : {resume['file']}")
    print(f"Lignes lues         : {resume['rows_read']}")
    print(f"Importées           : {resume['imported']}")
    print(f"Doublons ignorés    : {resume['skipped_duplicates']}")
    print(f"Lignes invalides    : {resume['skipped_invalid']}")
    print(f"Non catégorisées    : {resume['uncategorized']}")


def afficher_flux_mensuel(db):
    _titre("FLUX MENSUEL (revenus / dépenses / net)")
    conn = sqlite3.connect(db)
    rows = conn.execute("""
        SELECT strftime('%Y-%m', date) AS mois, type, SUM(amount)
        FROM transactions
        GROUP BY mois, type
        ORDER BY mois
    """).fetchall()
    conn.close()

    par_mois = {}
    for mois, type_, total in rows:
        par_mois.setdefault(mois, {"income": 0.0, "expense": 0.0})[type_] = total

    print(f"{'Mois':10} {'Revenus':>16} {'Dépenses':>16} {'Net':>16}")
    for mois in sorted(par_mois):
        rev = par_mois[mois]["income"]
        dep = par_mois[mois]["expense"]
        net = rev - dep
        print(f"{mois:10} {_euros(rev):>16} {_euros(dep):>16} {_euros(net):>16}")


def afficher_repartition_type(db):
    _titre("RÉPARTITION DES DÉPENSES PAR TYPE (fixe / variable / optimisable)")
    conn = sqlite3.connect(db)
    rows = conn.execute("""
        SELECT COALESCE(expense_type, '(non typé)') AS t, SUM(amount), COUNT(*)
        FROM transactions
        WHERE type = 'expense'
        GROUP BY t
        ORDER BY SUM(amount) DESC
    """).fetchall()
    conn.close()
    for t, total, n in rows:
        print(f"  {t:14} {_euros(total):>16}  ({n} opérations)")


def afficher_top_postes(db, limite=10):
    _titre(f"TOP {limite} POSTES DE DÉPENSE (par catégorie)")
    conn = sqlite3.connect(db)
    rows = conn.execute("""
        SELECT category, SUM(amount), COUNT(*)
        FROM transactions
        WHERE type = 'expense'
        GROUP BY category
        ORDER BY SUM(amount) DESC
        LIMIT ?
    """, (limite,)).fetchall()
    conn.close()
    for cat, total, n in rows:
        print(f"  {cat:22} {_euros(total):>16}  ({n} op.)")


def afficher_recurrences(analyzer):
    _titre("RÉCURRENCES DÉTECTÉES (même marchand sur >= 3 mois)")
    recs = analyzer.detect_recurrences()
    if not recs:
        print("  Aucune récurrence détectée.")
        return
    for r in recs:
        marque = "stable" if r["is_stable"] else f"variable (cv={r['cv']:.0%})"
        print(f"  {r['merchant']:22} {_euros(r['avg_amount']):>14}/op  "
              f"x{r['occurrences']} sur {r['months']} mois  [{marque}]")


def afficher_frais_bancaires(analyzer):
    _titre("FRAIS BANCAIRES — ALERTE PRIORITAIRE")
    frais = analyzer.detect_bank_fees()
    if not frais["by_month"]:
        print("  Aucun frais bancaire détecté.")
        return
    print(f"{'Mois':10} {'Impayés':>10} {'Montant':>16} {'Agios':>14} {'Autres':>14}")
    for mois, b in frais["by_month"].items():
        print(f"{mois:10} {b['impaye_count']:>10} "
              f"{_euros(b['impaye_total']):>16} {_euros(b['agios_total']):>14} "
              f"{_euros(b['autres_total']):>14}")
    print("-" * 68)
    print(f"  Total frais d'impayés : {frais['total_impaye_count']} occurrence(s) "
          f"= {_euros(frais['total_impaye_amount'])}")
    print(f"  Total agios/intérêts  : {_euros(frais['total_agios_amount'])}")
    print(f"  Total autres frais    : {_euros(frais['total_autres_amount'])}")
    print(f"  TOTAL FRAIS BANCAIRES : {_euros(frais['grand_total'])}")


def afficher_decouverts(analyzer):
    _titre("DÉCOUVERTS (solde < 0)")
    episodes = analyzer.detect_overdraft()
    if not episodes:
        print("  Aucune période de découvert.")
        return
    for e in episodes:
        print(f"  {e['start']} -> {e['end']}  "
              f"solde min {_euros(e['min_balance'])}  ({e['operations']} op.)")


def afficher_pics(analyzer):
    _titre("PICS (dépense >> médiane du poste, ex. régularisation)")
    spikes = analyzer.detect_spikes()
    if not spikes:
        print("  Aucun pic détecté.")
        return
    for s in spikes:
        print(f"  {s['poste']:22} {s['date']}  {_euros(s['amount'])}  "
              f"(x{s['ratio']:.1f} vs médiane {_euros(s['median'])})  {s['label']}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Import + analyse d'un relevé Boursorama.")
    parser.add_argument("fichier", help="Export Boursorama (.xlsx ou .csv)")
    parser.add_argument("--db", default=os.path.join(RACINE, "budget.db"),
                        help="Base SQLite cible (défaut : budget.db)")
    parser.add_argument("--rules", default=None,
                        help="Fichier de règles YAML (défaut : rules.yaml versionné)")
    parser.add_argument("--fresh", action="store_true",
                        help="Utilise une base temporaire jetable (n'écrit pas budget.db)")
    args = parser.parse_args(argv)

    if not os.path.exists(args.fichier):
        parser.error(f"Fichier introuvable : {args.fichier}")

    db = args.db
    if args.fresh:
        db = os.path.join(tempfile.mkdtemp(), "demo.db")
        print(f"[mode --fresh] base temporaire : {db}")

    engine = RulesEngine(rules_path=args.rules) if args.rules else RulesEngine()
    resume = si.import_statement(args.fichier, source="boursorama", db_path=db, categorizer=engine)
    analyzer = SpendingAnalyzer(db_path=db)

    afficher_resume_import(resume)
    afficher_flux_mensuel(db)
    afficher_repartition_type(db)
    afficher_top_postes(db)
    afficher_recurrences(analyzer)
    afficher_frais_bancaires(analyzer)
    afficher_decouverts(analyzer)
    afficher_pics(analyzer)
    print()


if __name__ == "__main__":
    main()

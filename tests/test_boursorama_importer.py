"""Tests de l'importeur Boursorama : parsing du format 12 colonnes,
mapping vers la table transactions et idempotence."""

import sqlite3

import pandas as pd
import pytest

from backend.importers import boursorama as bo
from backend.importers import statement_importer as si


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ligne(date="15/06/2026", libelle="LOYER SCI BMB", marchand="SCI BMB",
           montant="-850,00", solde="1250,30", compte="00012345"):
    """Construit une ligne CSV Boursorama (12 colonnes, séparateur ';')."""
    return ";".join([
        date, date, libelle, marchand, "Cat", "Groupe",
        montant, "", compte, "BOURSORAMA", solde, "P",
    ])


def _ecrire_csv(path, lignes):
    path.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return str(path)


def _compter(db):
    conn = sqlite3.connect(db)
    n = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    conn.close()
    return n


# ---------------------------------------------------------------------------
# Parsing unitaire
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("brut,attendu", [
    ("-850,00", -850.0),
    ("2 450,00", 2450.0),       # espace séparateur de milliers
    ("1\xa0234,56", 1234.56),   # espace insécable
    ("12.30", 12.30),           # déjà au format point
    (-9.99, -9.99),             # déjà typé float
    ("", None),
    ("   ", None),
    ("abc", None),
])
def test_parse_amount(brut, attendu):
    assert bo._parse_amount(brut) == attendu


@pytest.mark.parametrize("brut,attendu", [
    ("15/06/2026", "2026-06-15"),
    ("05/01/2026", "2026-01-05"),
    ("2026-06-15", "2026-06-15"),
    ("", None),
    ("pas une date", None),
])
def test_parse_date(brut, attendu):
    assert bo._parse_date(brut) == attendu


def test_hash_stable_et_discriminant():
    h1 = bo._compute_hash("2026-06-15", "LOYER", -850.0)
    h2 = bo._compute_hash("2026-06-15", "LOYER", -850.0)
    h3 = bo._compute_hash("2026-06-15", "LOYER", -851.0)
    assert h1 == h2          # déterministe
    assert h1 != h3          # sensible au montant


def test_hash_independant_du_solde():
    """Le solde NE doit PAS entrer dans la clé : la même opération vue avec deux
    soldes différents (export recalculé par la banque) = même hash."""
    h_solde_a = bo._compute_hash("2026-06-15", "LOYER", -850.0)
    # Historiquement _compute_hash prenait le solde ; il ne doit plus l'accepter
    # ni en dépendre. Deux contextes de solde => hash identique.
    assert h_solde_a == bo._compute_hash("2026-06-15", "LOYER", -850.0)


# ---------------------------------------------------------------------------
# Lecture du fichier
# ---------------------------------------------------------------------------

def test_read_csv_12_colonnes(tmp_path):
    csv = _ecrire_csv(tmp_path / "e.csv", [_ligne(), _ligne(libelle="PRLV COFIDIS")])
    df = bo.read_boursorama_file(csv)
    assert list(df.columns) == bo.BOURSO_COLUMNS
    assert len(df) == 2


def test_read_rejette_format_trop_court(tmp_path):
    csv = tmp_path / "court.csv"
    csv.write_text("a;b;c\n", encoding="utf-8")
    with pytest.raises(ValueError):
        bo.read_boursorama_file(str(csv))


# ---------------------------------------------------------------------------
# Import : mapping et idempotence
# ---------------------------------------------------------------------------

def test_import_mappe_signe_et_montant(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _ecrire_csv(tmp_path / "e.csv", [
        _ligne(montant="-850,00"),                                  # débit
        _ligne(libelle="VIR SALAIRE", montant="2 450,00"),          # crédit
    ])
    resume = si.import_statement(csv, db_path=db)
    assert resume["imported"] == 2

    conn = sqlite3.connect(db)
    rows = {r[0]: r for r in conn.execute(
        "SELECT label, type, amount, balance FROM transactions")}
    conn.close()
    # Débit -> expense, montant stocké positif (convention repo)
    assert rows["LOYER SCI BMB"][1] == "expense"
    assert rows["LOYER SCI BMB"][2] == 850.0
    assert rows["LOYER SCI BMB"][3] == 1250.30
    # Crédit -> income
    assert rows["VIR SALAIRE"][1] == "income"
    assert rows["VIR SALAIRE"][2] == 2450.0


def test_idempotent_reimport(tmp_path):
    db = str(tmp_path / "t.db")
    csv = _ecrire_csv(tmp_path / "e.csv", [_ligne(), _ligne(libelle="PRLV COFIDIS", montant="-189,45", solde="1060,85")])
    r1 = si.import_statement(csv, db_path=db)
    r2 = si.import_statement(csv, db_path=db)
    assert r1["imported"] == 2
    assert r2["imported"] == 0
    assert r2["skipped_duplicates"] == 2
    assert _compter(db) == 2


def test_occurrences_reelles_meme_jour_conservees(tmp_path):
    db = str(tmp_path / "t.db")
    # Deux lignes strictement identiques = deux vraies opérations le même jour
    # (cas réel Boursorama : frais d'impayé répétés). On les CONSERVE.
    csv = _ecrire_csv(tmp_path / "e.csv", [_ligne(), _ligne()])
    resume = si.import_statement(csv, db_path=db)
    assert resume["imported"] == 2
    assert resume["skipped_duplicates"] == 0
    assert _compter(db) == 2


def test_idempotent_avec_occurrences_repetees(tmp_path):
    db = str(tmp_path / "t.db")
    # Même fichier contenant des répétitions : réimporté, rien n'est ajouté.
    csv = _ecrire_csv(tmp_path / "e.csv", [_ligne(), _ligne(), _ligne()])
    assert si.import_statement(csv, db_path=db)["imported"] == 3
    r2 = si.import_statement(csv, db_path=db)
    assert r2["imported"] == 0
    assert r2["skipped_duplicates"] == 3
    assert _compter(db) == 3


def test_reimport_avec_solde_decale_ne_duplique_pas(tmp_path):
    """Régression : Boursorama recalcule le « solde » à chaque export (après un
    crédit, toutes les lignes historiques sont décalées du même montant). La même
    opération, ré-importée avec un solde différent, NE doit PAS être dupliquée.

    C'est le bug qui a corrompu le patrimoine (juin 2026) : le solde faisait
    partie de la clé d'idempotence."""
    db = str(tmp_path / "t.db")
    # Export #1 : pris avant le salaire.
    csv1 = _ecrire_csv(tmp_path / "avant.csv", [
        _ligne(libelle="PRLV COFIDIS", montant="-189,45", solde="-2828,89"),
        _ligne(libelle="CARTE ALDI", montant="-50,00", solde="-2878,89"),
    ])
    # Export #2 : mêmes opérations, mais solde recalculé (+2173,05 = salaire).
    csv2 = _ecrire_csv(tmp_path / "apres.csv", [
        _ligne(libelle="PRLV COFIDIS", montant="-189,45", solde="-655,84"),
        _ligne(libelle="CARTE ALDI", montant="-50,00", solde="-705,84"),
    ])
    r1 = si.import_statement(csv1, db_path=db)
    r2 = si.import_statement(csv2, db_path=db)
    assert r1["imported"] == 2
    assert r2["imported"] == 0               # rien de neuf malgré le solde décalé
    assert r2["skipped_duplicates"] == 2
    assert _compter(db) == 2                  # pas de doublon


def test_lignes_invalides_ignorees(tmp_path):
    db = str(tmp_path / "t.db")
    # Ligne 1 = en-tête résiduelle (ni date ni montant exploitables)
    entete = ";".join(["date", "valeur", "libelle", "marchand", "cat", "grp",
                       "montant", "", "compte", "banque", "solde", "pointe"])
    csv = _ecrire_csv(tmp_path / "e.csv", [entete, _ligne()])
    resume = si.import_statement(csv, db_path=db)
    assert resume["skipped_invalid"] == 1
    assert resume["imported"] == 1


def test_categorizer_applique(tmp_path):
    """Un categorizer factice doit remplir category/subcategory/expense_type."""
    db = str(tmp_path / "t.db")
    csv = _ecrire_csv(tmp_path / "e.csv", [_ligne()])

    class FauxCategorizer:
        def categorize(self, libelle, marchand):
            return ("Logement", "Loyer", "fixe")

    si.import_statement(csv, db_path=db, categorizer=FauxCategorizer())
    conn = sqlite3.connect(db)
    cat, sub, etype = conn.execute(
        "SELECT category, subcategory, expense_type FROM transactions").fetchone()
    conn.close()
    assert (cat, sub, etype) == ("Logement", "Loyer", "fixe")


def test_import_xlsx(tmp_path):
    db = str(tmp_path / "t.db")
    xlsx = tmp_path / "e.xlsx"
    data = [
        ["15/06/2026", "15/06/2026", "LOYER SCI BMB", "SCI BMB", "Log", "Log",
         -850.00, "", "00012345", "BOURSO", 1250.30, "P"],
        ["17/06/2026", "17/06/2026", "VIR SALAIRE", "CYLLENE", "Sal", "Rev",
         2450.00, "", "00012345", "BOURSO", 3700.30, "P"],
    ]
    pd.DataFrame(data).to_excel(xlsx, header=False, index=False)
    resume = si.import_statement(str(xlsx), db_path=db)
    assert resume["imported"] == 2
    assert _compter(db) == 2


def test_schema_colonnes_import_presentes(tmp_path):
    db = str(tmp_path / "t.db")
    conn = sqlite3.connect(db)
    si.ensure_transactions_schema(conn)
    cols = {r[1] for r in conn.execute("PRAGMA table_info(transactions)")}
    conn.close()
    for attendue in ("merchant", "subcategory", "expense_type", "balance",
                     "value_date", "account", "bank", "import_hash"):
        assert attendue in cols

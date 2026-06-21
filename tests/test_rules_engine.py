"""Tests du moteur de catégorisation par règles."""

import textwrap

import pytest

from backend.categorization.rules_engine import RulesEngine, TYPES_VALIDES


@pytest.fixture(scope="module")
def engine():
    """Moteur chargé avec le rules.yaml versionné par défaut."""
    return RulesEngine()


@pytest.mark.parametrize("libelle,marchand,cat,sous,type_", [
    ("LOYER SCI BMB", "SCI BMB", "Logement", "Loyer", "fixe"),
    ("PRLV COFIDIS", "COFIDIS", "Crédits", "Cofidis", "fixe"),
    ("PRELEVEMENT SOCRAM", "", "Crédits", "Crédit auto", "fixe"),
    ("ABO SPOTIFY", "SPOTIFY", "Abonnements", "Spotify", "optimisable"),
    ("CLAUDE.AI SUBSCRIPTION", "", "Abonnements", "Claude.ai", "optimisable"),
    ("FACTURE OCTOPUS ENERGY", "OCTOPUS", "Énergie", "Électricité & Gaz", "variable"),
    ("FRAIS PRLV IMP", "", "Frais bancaires", "Frais d'impayé", "optimisable"),
])
def test_recurrences_connues(engine, libelle, marchand, cat, sous, type_):
    assert engine.categorize(libelle, marchand) == (cat, sous, type_)


def test_revenu_sans_type(engine):
    """Le salaire (revenu) reçoit une catégorie mais pas de type fixe/variable."""
    cat, sous, type_ = engine.categorize("VIR SALAIRE", "CYLLENE")
    assert cat == "Salaire"
    assert type_ is None


def test_non_categorise_par_defaut(engine):
    cat, sous, type_ = engine.categorize("ACHAT BOULANGERIE DUPONT", "BOULANGERIE")
    assert cat == engine.default_category
    assert sous is None
    assert type_ is None


def test_insensible_a_la_casse(engine):
    haut = engine.categorize("PRLV COFIDIS", "")
    bas = engine.categorize("prlv cofidis", "")
    assert haut == bas


def test_tous_les_types_sont_valides(engine):
    """Chaque règle a un type vide ou dans {fixe, variable, optimisable}."""
    for rule in engine.rules:
        assert rule.type is None or rule.type in TYPES_VALIDES


def test_premiere_regle_qui_matche_gagne(tmp_path):
    """Vérifie l'ordre : la première règle matchée l'emporte."""
    yaml_path = tmp_path / "rules.yaml"
    yaml_path.write_text(textwrap.dedent("""
        default_category: "Non catégorisé"
        rules:
          - pattern: "SUPER"
            category: "Specifique"
            type: "fixe"
          - pattern: "MARCHE"
            category: "Generique"
            type: "variable"
    """), encoding="utf-8")
    eng = RulesEngine(rules_path=str(yaml_path))
    # "SUPER MARCHE" matche les deux : la 1re (Specifique) gagne.
    assert eng.categorize("SUPER MARCHE", "")[0] == "Specifique"


def test_motif_invalide_ignore(tmp_path):
    """Un motif regex invalide ne casse pas le chargement."""
    yaml_path = tmp_path / "rules.yaml"
    yaml_path.write_text(textwrap.dedent("""
        default_category: "Non catégorisé"
        rules:
          - pattern: "[invalide(regex"
            category: "Cassée"
          - pattern: "VALIDE"
            category: "OK"
    """), encoding="utf-8")
    eng = RulesEngine(rules_path=str(yaml_path))
    assert len(eng.rules) == 1
    assert eng.categorize("VALIDE", "")[0] == "OK"

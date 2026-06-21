"""
Moteur de catégorisation par règles.

Charge un fichier `rules.yaml` versionné et applique ses règles (motifs regex sur
le libellé et/ou le marchand) pour attribuer à chaque transaction :
    (categorie, sous_categorie, type)
où `type` ∈ {fixe, variable, optimisable} (ou None pour les revenus / non typé).

La PREMIÈRE règle qui matche gagne. Les lignes non reconnues reçoivent la
catégorie par défaut ("Non catégorisé").

Le moteur expose la méthode `categorize(libelle, marchand)` attendue par
l'importeur (`backend/importers/boursorama_importer.py`).
"""

import os
import re

import yaml

# Chemin par défaut du fichier de règles, co-localisé avec ce module.
RULES_PATH = os.path.join(os.path.dirname(__file__), "rules.yaml")

# Valeur de repli si rules.yaml ne définit pas de catégorie par défaut.
DEFAULT_CATEGORY = "Non catégorisé"

# Types valides pour le champ "type" d'une règle.
TYPES_VALIDES = {"fixe", "variable", "optimisable"}


class _Rule:
    """Représente une règle compilée."""

    __slots__ = ("name", "regex", "field", "category", "subcategory", "type")

    def __init__(self, name, regex, field, category, subcategory, type_):
        self.name = name
        self.regex = regex
        self.field = field
        self.category = category
        self.subcategory = subcategory
        self.type = type_


class RulesEngine:
    """Applique un jeu de règles de catégorisation chargé depuis un YAML."""

    def __init__(self, rules_path=RULES_PATH):
        self.rules_path = rules_path
        self.default_category = DEFAULT_CATEGORY
        self.rules = []
        self._load()

    def _load(self):
        """Charge et compile les règles depuis le fichier YAML."""
        with open(self.rules_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}

        self.default_category = data.get("default_category", DEFAULT_CATEGORY)

        for brute in data.get("rules", []):
            pattern = brute.get("pattern")
            category = brute.get("category")
            if not pattern or not category:
                # Une règle sans motif ni catégorie est ignorée silencieusement.
                continue

            field = (brute.get("field") or "both").lower()
            if field not in ("libelle", "marchand", "both"):
                field = "both"

            type_ = brute.get("type")
            if type_ is not None and type_ not in TYPES_VALIDES:
                # Type inconnu -> on le neutralise plutôt que de tout casser.
                type_ = None

            try:
                regex = re.compile(pattern, re.IGNORECASE)
            except re.error:
                # Motif invalide : on saute la règle sans interrompre l'import.
                continue

            self.rules.append(
                _Rule(
                    name=brute.get("name", ""),
                    regex=regex,
                    field=field,
                    category=category,
                    subcategory=brute.get("subcategory"),
                    type_=type_,
                )
            )

    def categorize(self, libelle, marchand=""):
        """Retourne (categorie, sous_categorie, type) pour une transaction.

        La première règle dont le motif matche le champ ciblé gagne. Si aucune
        règle ne matche, retourne (default_category, None, None).
        """
        libelle = libelle or ""
        marchand = marchand or ""

        for rule in self.rules:
            if rule.field == "libelle":
                cible = libelle
            elif rule.field == "marchand":
                cible = marchand
            else:  # both
                cible = f"{libelle} {marchand}"

            if rule.regex.search(cible):
                return rule.category, rule.subcategory, rule.type

        return self.default_category, None, None

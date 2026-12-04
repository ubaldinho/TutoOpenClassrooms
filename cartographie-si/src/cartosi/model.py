"""Constantes du modèle de domaine (voir docs/01-modele-domaine.md)."""

VERSION_INVENTAIRE = 1

TYPES_COMPOSANT = {
    "service", "api", "database", "queue", "cache", "storage", "lb", "saas", "script",
}

AUTHS = {"none", "apikey", "oauth2", "mtls"}

STATUTS_CONFIG = {"draft", "review", "approved", "deployed"}

STATUTS_RISQUE = {"ouvert", "mitige", "accepte", "ferme"}

CATEGORIES_RISQUE = {"confidentialite", "integrite", "disponibilite", "conformite"}

CLASSIFICATIONS = {"public", "interne", "confidentiel", "pii"}

NATURES_COUT = {"compute", "storage", "reseau", "licence", "saas", "humain"}

CRITICITE_MIN, CRITICITE_MAX = 1, 4
PROBABILITE_MIN, PROBABILITE_MAX = 1, 5
IMPACT_MIN, IMPACT_MAX = 1, 5

SEUIL_FAIBLE = 4
SEUIL_MOYEN = 9
SEUIL_ELEVE = 16


def niveau_risque(score: int) -> str:
    if score <= SEUIL_FAIBLE:
        return "faible"
    if score <= SEUIL_MOYEN:
        return "moyen"
    if score <= SEUIL_ELEVE:
        return "eleve"
    return "critique"

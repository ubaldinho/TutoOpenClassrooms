"""Registre des risques : scoring et vues dérivées."""

from .model import niveau_risque


def risques_avec_score(inv: dict) -> list[dict]:
    """Retourne les risques enrichis de leur score et niveau."""
    enrichis = []
    for r in inv.get("risques", []):
        score = r.get("probabilite", 0) * r.get("impact", 0) if isinstance(r, dict) else 0
        enrichis.append({**r, "score": score, "niveau": niveau_risque(score)})
    return enrichis


def matrice(inv: dict) -> list[list[str]]:
    """Matrice probabilité (5→1) × impact (1→5) remplie d'ids de risques."""
    grille = [["" for _ in range(5)] for _ in range(5)]
    for r in risques_avec_score(inv):
        p, i = r.get("probabilite", 0) - 1, r.get("impact", 0) - 1
        if 0 <= p < 5 and 0 <= i < 5:
            grille[p][i] = r.get("id", "?")
    return grille


def risques_critiques_ouverts(inv: dict) -> list[dict]:
    return [
        r
        for r in risques_avec_score(inv)
        if r["niveau"] == "critique" and r.get("statut") == "ouvert"
    ]

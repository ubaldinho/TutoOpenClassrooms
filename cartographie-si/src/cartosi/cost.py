"""Agrégation des coûts par environnement, équipe et nature."""

from collections import defaultdict


def _par(inv: dict, cle_groupe: str) -> dict[str, float]:
    par_id_composant = {
        c.get("id"): c for c in inv.get("composants", []) if isinstance(c, dict)
    }
    totaux: dict[str, float] = defaultdict(float)
    for cout in inv.get("couts", []):
        montant = cout.get("montant_mensuel") or 0
        comp = par_id_composant.get(cout.get("composant")) or {}
        totaux[comp.get(cle_groupe, "non classé")] += montant
    return dict(sorted(totaux.items(), key=lambda kv: -kv[1]))


def par_environnement(inv: dict) -> dict[str, float]:
    return _par(inv, "environnement")


def par_equipe(inv: dict) -> dict[str, float]:
    return _par(inv, "equipe")


def par_nature(inv: dict) -> dict[str, float]:
    totaux: dict[str, float] = defaultdict(float)
    for cout in inv.get("couts", []):
        totaux[cout.get("nature", "non classé")] += cout.get("montant_mensuel") or 0
    return dict(sorted(totaux.items(), key=lambda kv: -kv[1]))


def total(inv: dict) -> float:
    return sum(c.get("montant_mensuel") or 0 for c in inv.get("couts", []))


def devise_principale(inv: dict) -> str:
    devises = [c.get("devise") for c in inv.get("couts", []) if c.get("devise")]
    return max(set(devises), key=devises.count) if devises else "EUR"

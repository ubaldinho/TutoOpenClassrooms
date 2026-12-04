"""Chargement de l'inventaire YAML."""

from pathlib import Path

import yaml

from .model import VERSION_INVENTAIRE


class InventaireInvalide(Exception):
    """Le fichier n'a pas pu être lu ou n'est pas un inventaire."""


def charger(chemin: str | Path) -> dict:
    chemin = Path(chemin)
    if not chemin.exists():
        raise InventaireInvalide(f"fichier introuvable : {chemin}")
    try:
        donnees = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise InventaireInvalide(f"YAML illisible : {exc}") from exc
    if not isinstance(donnees, dict):
        raise InventaireInvalide("l'inventaire doit être un mapping YAML")
    version = donnees.get("version")
    if version != VERSION_INVENTAIRE:
        raise InventaireInvalide(
            f"version d'inventaire non supportée : {version!r} (attendu {VERSION_INVENTAIRE})"
        )
    for cle in ("environnements", "equipes", "composants"):
        if not isinstance(donnees.get(cle), list):
            raise InventaireInvalide(f"section obligatoire absente ou invalide : {cle}")
    return donnees

"""Rapport Markdown : inventaire, graphe, risques, coûts."""

import datetime

from . import cost, risk
from .validate import Probleme, valider

_TITRE_NIVEAU = {
    "faible": "🟢",
    "moyen": "🟡",
    "eleve": "🟠",
    "critique": "🔴",
}

_TITRE_SEVERITE = {"erreur": "❌", "avertissement": "⚠️"}


def generer(inv: dict, nom_source: str = "inventaire") -> str:
    problemes = valider(inv)
    lignes: list[str] = []
    _entete(lignes, inv, nom_source)
    _problemes(lignes, problemes)
    _composants(lignes, inv)
    _graphe(lignes, inv)
    _risques(lignes, inv)
    _couts(lignes, inv)
    _configs(lignes, inv)
    return "\n".join(lignes) + "\n"


def _entete(lignes: list[str], inv: dict, nom_source: str) -> None:
    lignes += [
        f"# Rapport CartoSI — {nom_source}",
        "",
        f"_Généré le {datetime.date.today().isoformat()} — "
        f"{len(inv.get('composants', []))} composants, "
        f"{len(inv.get('flux', []))} flux, "
        f"{len(inv.get('risques', []))} risques, "
        f"{len(inv.get('configs', []))} configs._",
        "",
    ]


def _problemes(lignes: list[str], problemes: list[Probleme]) -> None:
    erreurs = [p for p in problemes if p.severite == "erreur"]
    alertes = [p for p in problemes if p.severite == "avertissement"]
    lignes += [f"## Validation — {len(erreurs)} erreur(s), {len(alertes)} avertissement(s)", ""]
    if not problemes:
        lignes += ["✅ Aucun problème détecté.", ""]
    for p in problemes:
        lignes.append(f"- {_TITRE_SEVERITE[p.severite]} {p}")
    lignes.append("")


def _composants(lignes: list[str], inv: dict) -> None:
    lignes += ["## Inventaire des composants", ""]
    lignes += ["| Composant | Type | Env | Équipe | Criticité | Hébergeur |", "|---|---|---|---|---|---|"]
    for c in inv.get("composants", []):
        lignes.append(
            f"| `{c.get('id')}` — {c.get('nom', '')} | {c.get('type', '')} "
            f"| {c.get('environnement', '')} | {c.get('equipe', '')} "
            f"| {c.get('criticite', '')} | {c.get('hebergeur', '—')} |"
        )
    lignes.append("")

    apis = [c for c in inv.get("composants", []) if isinstance(c.get("api"), dict)]
    if apis:
        lignes += ["### APIs exposées", ""]
        lignes += ["| Composant | URL | Auth | Publique |", "|---|---|---|---|"]
        for c in apis:
            api = c["api"]
            lignes.append(
                f"| `{c['id']}` | {api.get('url', '—')} | {api.get('auth', '—')} "
                f"| {'oui' if api.get('exposee_publiquement') else 'non'} |"
            )
        lignes.append("")


def _graphe(lignes: list[str], inv: dict) -> None:
    lignes += ["## Graphe de dépendances", "", "```mermaid", "graph LR"]
    for c in inv.get("composants", []):
        style = "((( )))" if c.get("type") == "database" else ("[[ ]]" if c.get("type") == "api" else "[ ]")
        lignes.append(f'  {c["id"]}{style[0]}"{c.get("nom", c["id"])}"{style[-1]}')
    for f in inv.get("flux", []):
        etiquettes = [f.get("protocole", "")]
        if f.get("classification"):
            etiquettes.append(str(f["classification"]))
        label = " | ".join(e for e in etiquettes if e)
        lignes.append(f'  {f["source"]} -->|"{label}"| {f["destination"]}')
    for c in inv.get("composants", []):
        for dep in c.get("dependances") or []:
            lignes.append(f'  {c["id"]} -.->|dépend| {dep}')
    lignes += ["```", ""]


def _risques(lignes: list[str], inv: dict) -> None:
    risques = risk.risques_avec_score(inv)
    lignes += ["## Registre des risques", ""]
    if not risques:
        lignes += ["_Aucun risque déclaré._", ""]
        return

    lignes += [
        "| Risque | Composant | Catégorie | P | I | Score | Niveau | Statut |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(risques, key=lambda x: -x["score"]):
        lignes.append(
            f"| {r.get('titre', r.get('id'))} | `{r.get('composant')}` "
            f"| {r.get('categorie', '—')} | {r.get('probabilite')} | {r.get('impact')} "
            f"| {r['score']} | {_TITRE_NIVEAU[r['niveau']]} {r['niveau']} | {r.get('statut')} |"
        )
    lignes += ["", "### Matrice probabilité × impact", "", "| P \\ I | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    grille = risk.matrice(inv)
    for p in range(5, 0, -1):
        cellules = [grille[p - 1][i] or "—" for i in range(5)]
        lignes.append(f"| **{p}** | " + " | ".join(cellules) + " |")
    lignes.append("")


def _couts(lignes: list[str], inv: dict) -> None:
    devise = cost.devise_principale(inv)
    lignes += [f"## Coûts (total : {cost.total(inv):,.2f} {devise}/mois)", ""]
    vues = [
        ("Par environnement", cost.par_environnement(inv)),
        ("Par équipe", cost.par_equipe(inv)),
        ("Par nature", cost.par_nature(inv)),
    ]
    for titre, totaux in vues:
        lignes += [f"### {titre}", "", "| Groupe | Montant mensuel |", "|---|---|"]
        for groupe, montant in totaux.items():
            lignes.append(f"| {groupe} | {montant:,.2f} {devise} |")
        lignes.append("")


def _configs(lignes: list[str], inv: dict) -> None:
    lignes += ["## Configurations centralisées", ""]
    if not inv.get("configs"):
        lignes += ["_Aucune config déclarée._", ""]
        return
    lignes += ["| Config | Composant | Chemin | Statut | Version | Checksum |", "|---|---|---|---|---|---|"]
    for cfg in inv.get("configs", []):
        lignes.append(
            f"| `{cfg.get('id')}` | `{cfg.get('composant')}` | `{cfg.get('chemin', '—')}` "
            f"| {cfg.get('statut', '—')} | {cfg.get('version', '—')} "
            f"| {cfg.get('checksum', '—')} |"
        )
    lignes.append("")

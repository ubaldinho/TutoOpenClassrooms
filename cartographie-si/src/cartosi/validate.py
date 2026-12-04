"""Validation de l'inventaire : cohérence du modèle + règles cyber.

Chaque problème porte un code (E* = erreur bloquante, W* = avertissement),
documenté dans docs/01-modele-domaine.md.
"""

from dataclasses import dataclass

from . import model


@dataclass
class Probleme:
    code: str
    severite: str  # "erreur" | "avertissement"
    message: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.severite.upper()}: {self.message}"


def valider(inv: dict) -> list[Probleme]:
    v = _Validateur(inv)
    v.run()
    return v.problemes


class _Validateur:
    def __init__(self, inv: dict) -> None:
        self.inv = inv
        self.problemes: list[Probleme] = []

    def erreur(self, code: str, message: str) -> None:
        self.problemes.append(Probleme(code, "erreur", message))

    def alerte(self, code: str, message: str) -> None:
        self.problemes.append(Probleme(code, "avertissement", message))

    # ---------------------------------------------------------------- helpers

    def _ids_uniques(self, collection: str, items: list) -> set[str]:
        ids: set[str] = set()
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                self.erreur("E001", f"{collection}[{i}] : entrée non-mapping")
                continue
            ident = item.get("id")
            if not ident:
                self.erreur("E001", f"{collection}[{i}] : 'id' manquant")
            elif ident in ids:
                self.erreur("E001", f"{collection}[{i}] : 'id' dupliqué '{ident}'")
            else:
                ids.add(ident)
        return ids

    def _composants(self) -> list[dict]:
        return [c for c in self.inv.get("composants", []) if isinstance(c, dict)]

    # ------------------------------------------------------------------ règles

    def run(self) -> None:
        envs = set(self.inv.get("environnements") or [])
        equipes = set(self.inv.get("equipes") or [])
        comps = self._composants()

        ids_composants = self._ids_uniques("composants", comps)
        ids_configs = self._ids_uniques("configs", self.inv.get("configs", []))
        self._ids_uniques("flux", self.inv.get("flux", []))
        self._ids_uniques("risques", self.inv.get("risques", []))
        self._ids_uniques("couts", self.inv.get("couts", []))
        # configs vs autres collections partagent l'espace de nommage des cibles
        for ident in ids_composants & ids_configs:
            self.erreur("E001", f"id '{ident}' utilisé à la fois par un composant et une config")

        for c in comps:
            self._valider_composant(c, envs, equipes, ids_composants)

        for f in self.inv.get("flux", []):
            if isinstance(f, dict):
                self._ref(f, "source", ids_composants, "E003")
                self._ref(f, "destination", ids_composants, "E003")

        for r in self.inv.get("risques", []):
            if isinstance(r, dict):
                self._ref(r, "composant", ids_composants, "E004")
                self._valider_risque(r)

        for cfg in self.inv.get("configs", []):
            if isinstance(cfg, dict):
                self._ref(cfg, "composant", ids_composants, "E004")
                self._valider_config(cfg)

        for cout in self.inv.get("couts", []):
            if isinstance(cout, dict):
                self._ref(cout, "composant", ids_composants, "E004")
                self._valider_cout(cout)

    def _valider_composant(self, c: dict, envs: set, equipes: set, ids: set[str]) -> None:
        cid = c.get("id") or "<sans-id>"

        if c.get("type") not in model.TYPES_COMPOSANT:
            self.erreur("E006", f"composant '{cid}' : type inconnu {c.get('type')!r}")

        crit = c.get("criticite")
        if not isinstance(crit, int) or not (model.CRITICITE_MIN <= crit <= model.CRITICITE_MAX):
            self.erreur(
                "E008",
                f"composant '{cid}' : criticité {crit!r} hors {model.CRITICITE_MIN}–{model.CRITICITE_MAX}",
            )

        env = c.get("environnement")
        if env not in envs:
            self.erreur("E011", f"composant '{cid}' : environnement '{env}' non déclaré")

        if not c.get("equipe"):
            self.alerte("W012", f"composant '{cid}' : aucune équipe responsable")
        elif c.get("equipe") not in equipes:
            self.erreur("E011", f"composant '{cid}' : équipe '{c.get('equipe')}' non déclarée")

        for dep in c.get("dependances") or []:
            if dep not in ids:
                self.erreur("E002", f"composant '{cid}' : dépendance inconnue '{dep}'")

        api = c.get("api")
        if isinstance(api, dict):
            self._valider_api(cid, api)

    def _valider_api(self, cid: str, api: dict) -> None:
        auth = api.get("auth")
        if auth not in model.AUTHS:
            self.erreur("E007", f"composant '{cid}' (api) : auth inconnue {auth!r}")
            return
        if api.get("exposee_publiquement"):
            if auth == "none":
                self.erreur(
                    "E009",
                    f"composant '{cid}' : API publique sans authentification (url {api.get('url')!r})",
                )
            elif auth == "apikey":
                self.alerte(
                    "W010",
                    f"composant '{cid}' : API publique en 'apikey', préférer oauth2 ou mtls",
                )

    def _valider_risque(self, r: dict) -> None:
        rid = r.get("id") or "<sans-id>"
        if r.get("statut") not in model.STATUTS_RISQUE:
            self.erreur("E007", f"risque '{rid}' : statut inconnu {r.get('statut')!r}")
        if r.get("categorie") not in model.CATEGORIES_RISQUE:
            self.erreur("E007", f"risque '{rid}' : catégorie inconnue {r.get('categorie')!r}")
        for champ, lo, hi in (
            ("probabilite", model.PROBABILITE_MIN, model.PROBABILITE_MAX),
            ("impact", model.IMPACT_MIN, model.IMPACT_MAX),
        ):
            val = r.get(champ)
            if not isinstance(val, int) or not (lo <= val <= hi):
                self.erreur("E008", f"risque '{rid}' : {champ} {val!r} hors {lo}–{hi}")
        score = score_risque(r)
        if (
            score is not None
            and model.niveau_risque(score) == "critique"
            and r.get("statut") == "ouvert"
            and not (r.get("mesures") or [])
        ):
            self.alerte(
                "W013",
                f"risque '{rid}' : niveau critique, ouvert et sans mesures — "
                "mitiger ou l'accepter explicitement avec un plan",
            )

    def _valider_config(self, cfg: dict) -> None:
        ident = cfg.get("id") or "<sans-id>"
        if cfg.get("statut") not in model.STATUTS_CONFIG:
            self.erreur("E007", f"config '{ident}' : statut inconnu {cfg.get('statut')!r}")
        if cfg.get("statut") == "deployed" and not cfg.get("checksum"):
            self.alerte(
                "W015",
                f"config '{ident}' : statut 'deployed' sans checksum — "
                "l'état appliqué au parc n'est pas vérifiable",
            )

    def _valider_cout(self, cout: dict) -> None:
        ident = cout.get("id") or "<sans-id>"
        if cout.get("nature") not in model.NATURES_COUT:
            self.erreur("E007", f"coût '{ident}' : nature inconnue {cout.get('nature')!r}")
        montant = cout.get("montant_mensuel")
        if not isinstance(montant, (int, float)) or isinstance(montant, bool) or montant < 0:
            self.erreur("E005", f"coût '{ident}' : montant_mensuel invalide {montant!r}")

    def _ref(self, item: dict, champ: str, ids: set[str], code: str) -> None:
        cible = item.get(champ)
        ident = item.get("id") or "<sans-id>"
        if cible not in ids:
            self.erreur(code, f"'{ident}' : {champ} inconnu '{cible}'")


def score_risque(risque: dict) -> int | None:
    p, i = risque.get("probabilite"), risque.get("impact")
    if isinstance(p, int) and isinstance(i, int):
        return p * i
    return None

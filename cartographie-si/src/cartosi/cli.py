"""CLI CartoSI : validate / report."""

import argparse
import sys
from pathlib import Path

from .loader import InventaireInvalide, charger
from .report import generer
from .validate import valider


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="cartosi", description=__doc__)
    sous = parser.add_subparsers(dest="commande", required=True)

    p_val = sous.add_parser("validate", help="valider un inventaire (0 = OK)")
    p_val.add_argument("inventaire", help="chemin du YAML d'inventaire")

    p_rep = sous.add_parser("report", help="générer un rapport Markdown")
    p_rep.add_argument("inventaire", help="chemin du YAML d'inventaire")
    p_rep.add_argument("-o", "--output", help="fichier de sortie (sinon stdout)")

    args = parser.parse_args(argv)

    try:
        inv = charger(args.inventaire)
    except InventaireInvalide as exc:
        print(f"ERREUR: {exc}", file=sys.stderr)
        return 2

    if args.commande == "validate":
        problemes = valider(inv)
        erreurs = [p for p in problemes if p.severite == "erreur"]
        alertes = [p for p in problemes if p.severite == "avertissement"]
        for p in problemes:
            print(p)
        print(
            f"\n{len(erreurs)} erreur(s), {len(alertes)} avertissement(s) — "
            + ("INVENTAIRE VALIDE" if not erreurs else "INVENTAIRE INVALIDE")
        )
        return 0 if not erreurs else 1

    rapport = generer(inv, Path(args.inventaire).name)
    if args.output:
        Path(args.output).write_text(rapport, encoding="utf-8")
        print(f"rapport écrit : {args.output}")
    else:
        sys.stdout.write(rapport)
    return 0


if __name__ == "__main__":
    sys.exit(main())

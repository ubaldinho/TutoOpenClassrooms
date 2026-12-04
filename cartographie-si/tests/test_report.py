import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cartosi.loader import charger
from cartosi.report import generer

EXEMPLE = Path(__file__).resolve().parents[1] / "examples" / "inventory.yaml"


class TestRapport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rapport = generer(charger(EXEMPLE), "inventory.yaml")

    def test_sections_presents(self):
        for section in (
            "# Rapport CartoSI",
            "## Validation",
            "## Inventaire des composants",
            "### APIs exposées",
            "## Graphe de dépendances",
            "## Registre des risques",
            "### Matrice probabilité × impact",
            "## Coûts (total :",
            "## Configurations centralisées",
        ):
            self.assertIn(section, self.rapport)

    def test_graphe_mermaid_contient_les_flux(self):
        self.assertIn("```mermaid", self.rapport)
        self.assertIn('front-web -->|"https | interne"| api-orders', self.rapport)

    def test_matrice_contient_un_risque(self):
        self.assertIn("risk-orders-bruteforce", self.rapport)

    def test_couts_agreges(self):
        self.assertIn("| prod |", self.rapport)
        self.assertIn("| platform |", self.rapport)


if __name__ == "__main__":
    unittest.main()

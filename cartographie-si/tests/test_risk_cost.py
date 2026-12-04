import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cartosi.cost import devise_principale, par_equipe, total
from cartosi.model import niveau_risque
from cartosi.risk import matrice, risques_critiques_ouverts, risques_avec_score


def inventaire() -> dict:
    return {
        "environnements": ["prod"],
        "equipes": ["platform", "data"],
        "composants": [
            {"id": "app", "equipe": "platform", "environnement": "prod"},
            {"id": "db", "equipe": "data", "environnement": "prod"},
        ],
        "couts": [
            {"id": "c1", "composant": "app", "nature": "compute", "montant_mensuel": 100, "devise": "EUR"},
            {"id": "c2", "composant": "db", "nature": "storage", "montant_mensuel": 50, "devise": "EUR"},
        ],
        "risques": [
            {"id": "r1", "composant": "app", "probabilite": 3, "impact": 4, "statut": "ouvert", "mesures": ["m"]},
            {"id": "r2", "composant": "db", "probabilite": 5, "impact": 5, "statut": "ouvert", "mesures": []},
            {"id": "r3", "composant": "db", "probabilite": 1, "impact": 1, "statut": "ferme"},
        ],
    }


class TestRisques(unittest.TestCase):
    def test_scores_et_niveaux(self):
        enrichis = {r["id"]: r for r in risques_avec_score(inventaire())}
        self.assertEqual(enrichis["r1"]["score"], 12)
        self.assertEqual(enrichis["r1"]["niveau"], "eleve")
        self.assertEqual(enrichis["r3"]["niveau"], "faible")

    def test_niveaux_seuils(self):
        self.assertEqual(niveau_risque(4), "faible")
        self.assertEqual(niveau_risque(5), "moyen")
        self.assertEqual(niveau_risque(16), "eleve")
        self.assertEqual(niveau_risque(20), "critique")

    def test_critiques_ouverts(self):
        ids = [r["id"] for r in risques_critiques_ouverts(inventaire())]
        self.assertEqual(ids, ["r2"])

    def test_matrice_place_les_risques(self):
        grille = matrice(inventaire())
        self.assertEqual(grille[2][3], "r1")
        self.assertEqual(grille[4][4], "r2")


class TestCouts(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total(inventaire()), 150.0)

    def test_par_equipe(self):
        self.assertEqual(par_equipe(inventaire()), {"platform": 100.0, "data": 50.0})

    def test_devise_principale(self):
        self.assertEqual(devise_principale(inventaire()), "EUR")


if __name__ == "__main__":
    unittest.main()

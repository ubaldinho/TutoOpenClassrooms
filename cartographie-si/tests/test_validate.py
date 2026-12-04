import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cartosi.loader import charger
from cartosi.validate import valider

EXEMPLE = Path(__file__).resolve().parents[1] / "examples" / "inventory.yaml"


def inventaire_minimal() -> dict:
    return {
        "version": 1,
        "environnements": ["prod"],
        "equipes": ["platform"],
        "composants": [
            {
                "id": "app",
                "nom": "App",
                "type": "service",
                "environnement": "prod",
                "equipe": "platform",
                "criticite": 2,
            }
        ],
    }


class TestExempleFourni(unittest.TestCase):
    def setUp(self):
        self.inv = charger(EXEMPLE)

    def test_exemple_sans_erreur(self):
        erreurs = [p for p in valider(self.inv) if p.severite == "erreur"]
        self.assertEqual(erreurs, [])

    def test_exemple_declare_ses_regles_attendues(self):
        codes = {p.code for p in valider(self.inv)}
        self.assertIn("W010", codes)
        self.assertIn("W013", codes)


class TestRegles(unittest.TestCase):
    def test_id_duplique(self):
        inv = inventaire_minimal()
        inv["composants"].append(dict(inv["composants"][0]))
        codes = {p.code for p in valider(inv)}
        self.assertIn("E001", codes)

    def test_dependance_inconnue(self):
        inv = inventaire_minimal()
        inv["composants"][0]["dependances"] = ["inconnu"]
        self.assertIn("E002", {p.code for p in valider(inv)})

    def test_flux_composant_inconnu(self):
        inv = inventaire_minimal()
        inv["flux"] = [{"id": "f1", "source": "app", "destination": "fantome", "protocole": "tcp"}]
        self.assertIn("E003", {p.code for p in valider(inv)})

    def test_api_publique_sans_auth(self):
        inv = inventaire_minimal()
        inv["composants"][0]["api"] = {
            "url": "https://x.fr",
            "auth": "none",
            "exposee_publiquement": True,
        }
        problemes = valider(inv)
        self.assertIn("E009", {p.code for p in problemes})

    def test_api_publique_apikey_avertit_sans_bloquer(self):
        inv = inventaire_minimal()
        inv["composants"][0]["api"] = {
            "url": "https://x.fr",
            "auth": "apikey",
            "exposee_publiquement": True,
        }
        problemes = valider(inv)
        self.assertIn("W010", {p.code for p in problemes})
        self.assertNotIn("E009", {p.code for p in problemes})

    def test_type_inconnu(self):
        inv = inventaire_minimal()
        inv["composants"][0]["type"] = "supernova"
        self.assertIn("E006", {p.code for p in valider(inv)})

    def test_criticite_hors_bornes(self):
        inv = inventaire_minimal()
        inv["composants"][0]["criticite"] = 9
        self.assertIn("E008", {p.code for p in valider(inv)})

    def test_environnement_non_declare(self):
        inv = inventaire_minimal()
        inv["composants"][0]["environnement"] = "lune"
        self.assertIn("E011", {p.code for p in valider(inv)})

    def test_cout_negatif(self):
        inv = inventaire_minimal()
        inv["couts"] = [
            {"id": "c1", "composant": "app", "nature": "compute", "montant_mensuel": -5, "devise": "EUR"}
        ]
        self.assertIn("E005", {p.code for p in valider(inv)})

    def test_risque_references_et_bornes(self):
        inv = inventaire_minimal()
        inv["risques"] = [
            {
                "id": "r1",
                "composant": "fantome",
                "titre": "x",
                "categorie": "confidentialite",
                "probabilite": 0,
                "impact": 4,
                "statut": "ouvert",
                "mesures": [],
            }
        ]
        codes = {p.code for p in valider(inv)}
        self.assertIn("E004", codes)
        self.assertIn("E008", codes)

    def test_risque_critique_ouvert_sans_mesures_avertit(self):
        inv = inventaire_minimal()
        inv["risques"] = [
            {
                "id": "r1",
                "composant": "app",
                "titre": "x",
                "categorie": "disponibilite",
                "probabilite": 5,
                "impact": 5,
                "statut": "ouvert",
                "mesures": [],
            }
        ]
        self.assertIn("W013", {p.code for p in valider(inv)})

    def test_risque_critique_mitige_n_avertit_pas(self):
        inv = inventaire_minimal()
        inv["risques"] = [
            {
                "id": "r1",
                "composant": "app",
                "titre": "x",
                "categorie": "disponibilite",
                "probabilite": 5,
                "impact": 5,
                "statut": "mitige",
                "mesures": ["redondance"],
            }
        ]
        self.assertNotIn("W013", {p.code for p in valider(inv)})

    def test_config_deployee_sans_checksum_avertit(self):
        inv = inventaire_minimal()
        inv["configs"] = [{"id": "cfg", "composant": "app", "chemin": "/etc/app", "statut": "deployed"}]
        self.assertIn("W015", {p.code for p in valider(inv)})

    def test_statut_config_inconnu(self):
        inv = inventaire_minimal()
        inv["configs"] = [{"id": "cfg", "composant": "app", "chemin": "/etc/app", "statut": "peut-être"}]
        self.assertIn("E007", {p.code for p in valider(inv)})

    def test_inventaire_minimal_valide(self):
        problemes = [p for p in valider(inventaire_minimal()) if p.severite == "erreur"]
        self.assertEqual(problemes, [])


if __name__ == "__main__":
    unittest.main()

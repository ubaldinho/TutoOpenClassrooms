# CartoSI — Cartographie du SI : outils, risques cyber & coûts

**Objectif** : disposer d'une source de vérité unique et déclarative décrivant
tout ce qui est déployé (services, APIs, bases, files, SaaS, configs), avec
pour chaque élément ses **risques cyber** et ses **coûts** — et un cycle de vie
complet : **centraliser → modifier → valider → réinjecter dans le parc**.

## Principes de conception

1. **Déclaratif d'abord** : l'inventaire est un ensemble de fichiers YAML
   versionnés dans Git. Git est la source de vérité (approche GitOps) : toute
   modification est une branche + revue + validation, toute réinjection est
   traçable et réversible.
2. **Un modèle, plusieurs vues** : le même inventaire alimente la vue
   d'ensemble (graphe), la vue risques (matrice), la vue coûts (agrégats) et
   les exports vers le parc (configs).
3. **Validation continue** : à chaque modification, des règles de cohérence et
   des règles cyber bloquent les états impossibles ou dangereux
   (ex. une API publique sans authentification).
4. **Incrémental** : chaque jalon (M0 → M4) livre un prototype utilisable seul.

## Jalons (prototypes incrémentaux)

| Jalon | Livrable | État |
|---|---|---|
| **M0** | Modèle de domaine + format d'inventaire + CLI (`validate`, `report`) + rapport Markdown avec graphe, matrice de risques, coûts | ✅ prototype |
| **M1** | Vue d'ensemble web : serveur local + page HTML interactive (graphe, filtres env/équipe/risques) | 🔜 |
| **M2** | Workflow d'édition/validation : statuts de configs (draft→review→approved→deployed), revue par équipe, signatures | 🔜 |
| **M3** | Réinjection dans le parc : génération des configs cibles (nginx, k8s, DNS…) + application GitOps | 🔜 |
| **M4** | Ingestion automatique : scan cloud/k8s/OpenAPI, détection de dérive entre inventaire et réalité | 🔜 |

## Démarrage rapide

```bash
cd cartographie-si
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# Valider un inventaire
python -m cartosi validate examples/inventory.yaml

# Générer le rapport (inventaire + risques + coûts + graphe)
python -m cartosi report examples/inventory.yaml -o rapport.md

# Lancer les tests
python -m unittest discover -s tests -v
```

## Structure

```
cartographie-si/
├── docs/
│   ├── 00-vision.md             # problématique, périmètre, utilisateurs
│   ├── 01-modele-domaine.md     # entités, attributs, règles
│   ├── 02-workflow-cycle-vie.md # centraliser → modifier → valider → réinjecter
│   └── 03-roadmap.md            # jalons détaillés, critères d'acceptation
├── schemas/inventory.schema.json
├── examples/inventory.yaml      # SI d'exemple (valide)
├── src/cartosi/                 # CLI et moteur (M0)
└── tests/
```

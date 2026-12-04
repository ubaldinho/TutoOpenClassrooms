# 03 — Roadmap des prototypes incrémentaux

Chaque jalon livre un prototype utilisable **seul**, sans dépendre du suivant.
Critère de passage : le jalon est utilisé en conditions réelles sur un périmètre
réduit avant d'entamer le suivant.

## M0 — Socle déclaratif & validation (✅ livré)

**But** : prouver que le modèle décrit un vrai SI et détecte les états dangereux.

- Format YAML + schéma de référence (`schemas/inventory.schema.json`).
- CLI `cartosi validate` : 11 erreurs, 5 avertissements (codes documentés).
- CLI `cartosi report` : inventaire, graphe Mermaid, matrice des risques, coûts agrégés.
- SI d'exemple complet (`examples/inventory.yaml`).
- Tests unitaires (stdlib `unittest`).

**Critères d'acceptation** : `validate` sur l'exemple → 0 erreur ;
rapport lisible par un RSSI et un financier sans explication supplémentaire.

## M1 — Vue d'ensemble web

**But** : la cartographie devient interactive pour les non-techniciens.

- Serveur local (stdlib `http.server` puis FastAPI) servant l'inventaire en JSON.
- Page unique : graphe interactif (filtres env/équipe/type/criticité),
  fiche composant (risques, coûts, configs, flux), matrice de risques cliquable.
- Génération statique optionnelle (`cartosi site -o site/`) pour publier sur un intranet.

**Critères** : retrouver en < 30 s « tout ce qui touche à la base de commandes en prod ».

## M2 — Workflow d'édition & validation

**But** : plusieurs équipes modifient l'inventaire sans le corrompre.

- CLI `cartosi check-pr` branché sur la CI : verdict par fichier modifié.
- Attribution des revues : PR routée vers l'équipe propriétaire des composants touchés ;
  RSSI obligatoire si la PR touche un `risque`, une `api` publique ou une criticité 1.
- `cartosi approve <config-id>` : passage `review → approved` signé (commit signé).
- Diff de configs (`cartosi diff`) : rendu lisible des changements avant approbation.

**Critères** : une PR invalide est bloquée par la CI avec des messages actionnables.

## M3 — Réinjection dans le parc

**But** : l'état validé devient l'état réel.

- Générateurs par cible : `cartosi export --target nginx|k8s|dns|env-files`.
  Le contenu `contenu` des configs `approved` est écrit dans les dépôts/fichiers cibles.
- Agent GitOps (pull) qui applique et remonte les `checksum` observés
  (passage `approved → deployed` automatique).
- Jamais de push direct : l'inventaire reste la seule source, le parc est en mode « tirage ».

**Critères** : réinjection d'une config nginx de bout en bout, avec checksum vérifié.

## M4 — Ingestion automatique & détection de dérive

**But** : l'inventaire reste vrai sans saisie manuelle permanente.

- Connecteurs de découverte : cloud (tags/ressources), k8s (deployments/services),
  OpenAPI (spécs exposées), annuaire SaaS.
- `cartosi sync <connecteur>` : produit un diff `réel → inventaire` et ouvre
  une PR de mise à jour (jamais d'écriture directe).
- Détection de dérive : checksum réels ≠ inventaire → alerte + PR.
- Enrichissement risques : règles combinant classification des flux, exposition
  publique, tags de conformité (RGPD, PCI-DSS) et criticité.

**Critères** : un composant créé hors inventaire apparaît en PR le jour même.

## Arbitrages ouverts (à trancher avant M1)

- UI : single-file HTML (zéro dépendance) vs framework léger — décision au moment de M1.
- Multi-fichiers : l'inventaire actuel est un seul YAML ; le découpage par équipe
  (`inventaire/<equipe>.yaml`) se fait au passage à M2, quand les PRs concurrentes
  apparaissent.
- Stockage des contenus de configs : inline (M0) vs refs Git (`repo@ref:path`) —
  à arbitrer selon la taille réelle des configs.

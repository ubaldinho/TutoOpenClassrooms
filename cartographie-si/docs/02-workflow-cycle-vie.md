# 02 — Workflow du cycle de vie (centraliser → modifier → valider → réinjecter)

## Principe : Git comme source de vérité

L'inventaire vit dans un dépôt Git dédié (ici : dossier `cartographie-si/`).
Chaque état du parc est un commit ; chaque modification passe par le même
circuit qu'un livrable logiciel.

```
            ┌────────── 1. CENTRALISER ──────────┐
            │ inventaire YAML versionné dans Git │
            └──────────────┬─────────────────────┘
                           ▼
            ┌────────── 2. MODIFIER ─────────────┐
            │ branche + modification YAML        │
            │ (humain, script d'ingestion M4,    │
            │  ou génération depuis le réel)     │
            └──────────────┬─────────────────────┘
                           ▼
            ┌────────── 3. VALIDER ──────────────┐
            │ cartosi validate  (CI, bloquant)   │
            │  - cohérence du modèle (E*)        │
            │  - règles cyber (E009, W010, W013) │
            │ revue humaine : propriétaire       │
            │ d'équipe + RSSI si risque/coût     │
            └──────────────┬─────────────────────┘
                           ▼
            ┌────────── 4. RÉINJECTER (M3) ──────┐
            │ cartosi export → configs cibles    │
            │ (nginx, k8s, DNS…)                 │
            │ application GitOps par un agent    │
            │ qui tire l'état `approved`         │
            └────────────────────────────────────┘
```

## Statuts d'une config

| Statut | Signification | Qui valide |
|---|---|---|
| `draft` | modification en cours | auteur |
| `review` | soumise à revue | propriétaire de l'équipe |
| `approved` | validée, prête à être réinjectée | propriétaire + RSSI si impact sécurité |
| `deployed` | appliquée au parc + `checksum` vérifié | agent GitOps |

Une PR ne peut être fusionnée que si `cartosi validate` retourne **0 erreur**
(les avertissements sont listés mais non bloquants, sauf décision contraire).

## Traçabilité

- **Qui** : auteur du commit + revues de la PR.
- **Quoi** : diff YAML lisible (le format est conçu pour produire des diffs stables : listes triées, ids stables).
- **Quand déployé** : statut `deployed` + `checksum` du contenu réellement appliqué.
- **Retour arrière** : `git revert` du commit + re-réinjection (l'état précédent est par construction un état valide).

## Réinjection sans boucle de dérive

1. L'agent GitOps applique l'état `approved` de l'inventaire.
2. Après application, l'agent remonte le `checksum` observé sur la cible →
   la config passe à `deployed`.
3. Si l'état réel diverge (drift), M4 détecte l'écart entre inventaire et
   réalité et ouvre une PR de correction ou une alerte.

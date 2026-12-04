# 00 — Vision

## Problème

Dans un SI, l'information sur ce qui est déployé est éclatée : consoles cloud,
repos Git, wikis, têtes des équipes. Il n'existe ni vue d'ensemble, ni lien
entre les composants, leurs **risques cyber** et leurs **coûts**. Les
modifications de configuration sont appliquées sans validation centralisée,
sans traçabilité, et dérivent de l'état documenté.

## Solution

**CartoSI** = un inventaire déclaratif centralisé + un moteur de validation +
des vues (graphe, risques, coûts) + un canal de réinjection.

```
┌──────────────────────── Inventaire YAML (Git) ────────────────────────┐
│  composants · APIs · configs · flux · risques · coûts · équipes       │
└──────┬───────────────────────┬──────────────────────┬─────────────────┘
       │ validate              │ report / UI          │ export
       ▼                       ▼                      ▼
  Erreurs & règles      Vue d'ensemble,        Configs réinjectées
  cyber bloquantes      matrice risques,       dans le parc (nginx,
  (CI)                  coûts par équipe/env   k8s, DNS…) — GitOps
```

## Utilisateurs

| Profil | Besoin | Vue |
|---|---|---|
| RSSI / sécurité | cartographie des risques, détecter les expositions | matrice des risques, règles cyber |
| Direction / finance | coûts par équipe, environnement, nature | agrégats de coûts |
| Ops / plateformes | état de ce qui tourne, configs centralisées, réinjection | graphe, configs |
| Développeurs | documenter une API, ses dépendances, sa criticité | inventaire, graphe |

## Périmètre M0 (ce prototype)

- Description déclarative d'un parc : composants, APIs, configs, flux, risques, coûts.
- Validation : cohérence du modèle + règles cyber bloquantes/avertissements.
- Rapport Markdown : inventaire, graphe de dépendances (Mermaid), matrice des risques, coûts agrégés.

## Hors périmètre M0

Découverte automatique (scan cloud), UI web, application des configs au parc, IAM. Voir `03-roadmap.md`.

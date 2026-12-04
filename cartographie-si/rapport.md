# Rapport CartoSI — inventory.yaml

_Généré le 2026-12-04 — 9 composants, 5 flux, 4 risques, 3 configs._

## Validation — 0 erreur(s), 2 avertissement(s)

- ⚠️ [W010] AVERTISSEMENT: composant 'api-orders-staging' : API publique en 'apikey', préférer oauth2 ou mtls
- ⚠️ [W013] AVERTISSEMENT: risque 'risk-staging-apikey' : niveau critique, ouvert et sans mesures — mitiger ou l'accepter explicitement avec un plan

## Inventaire des composants

| Composant | Type | Env | Équipe | Criticité | Hébergeur |
|---|---|---|---|---|---|
| `front-web` — Front web client | service | prod | platform | 1 | aws/eu-west-3 |
| `api-orders` — API Commandes | api | prod | platform | 1 | aws/eu-west-3 |
| `api-billing` — API Facturation | api | prod | bizdev | 2 | aws/eu-west-3 |
| `db-orders` — Base commandes | database | prod | data | 1 | aws/eu-west-3 |
| `db-billing` — Base facturation | database | prod | bizdev | 2 | aws/eu-west-3 |
| `queue-traitement` — File de traitement asynchrone | queue | prod | platform | 2 | aws/eu-west-3 |
| `worker-notifications` — Worker notifications | service | prod | platform | 3 | aws/eu-west-3 |
| `saas-email` — SaaS e-mails transactionnels | saas | prod | platform | 3 | saas/externe |
| `api-orders-staging` — API Commandes (staging) | api | staging | platform | 4 | aws/eu-west-3 |

### APIs exposées

| Composant | URL | Auth | Publique |
|---|---|---|---|
| `api-orders` | https://api.exemple.fr/v1/orders | oauth2 | oui |
| `api-billing` | https://billing.internal.exemple.fr/v1 | mtls | non |
| `api-orders-staging` | https://staging-api.exemple.fr/v1/orders | apikey | oui |

## Graphe de dépendances

```mermaid
graph LR
  front-web["Front web client"]
  api-orders["API Commandes"]
  api-billing["API Facturation"]
  db-orders("Base commandes")
  db-billing("Base facturation")
  queue-traitement["File de traitement asynchrone"]
  worker-notifications["Worker notifications"]
  saas-email["SaaS e-mails transactionnels"]
  api-orders-staging["API Commandes (staging)"]
  front-web -->|"https | interne"| api-orders
  api-orders -->|"postgres/tcp | pii"| db-orders
  api-billing -->|"postgres/tcp | confidentiel"| db-billing
  api-orders -->|"amqp/tls | interne"| queue-traitement
  worker-notifications -->|"https | pii"| saas-email
  front-web -.->|dépend| api-orders
  api-orders -.->|dépend| db-orders
  api-orders -.->|dépend| queue-traitement
  api-billing -.->|dépend| db-billing
  queue-traitement -.->|dépend| worker-notifications
  worker-notifications -.->|dépend| saas-email
```

## Registre des risques

| Risque | Composant | Catégorie | P | I | Score | Niveau | Statut |
|---|---|---|---|---|---|---|---|
| Clé API statique sur un environnement exposé | `api-orders-staging` | confidentialite | 5 | 4 | 20 | 🔴 critique | ouvert |
| Force brute sur /login | `api-orders` | confidentialite | 3 | 4 | 12 | 🟠 eleve | ouvert |
| Sauvegardes non chiffrées | `db-orders` | integrite | 2 | 5 | 10 | 🟠 eleve | mitige |
| Données personnelles chez un tiers sans DPA à jour | `saas-email` | conformite | 2 | 4 | 8 | 🟡 moyen | ouvert |

### Matrice probabilité × impact

| P \ I | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | — | — | — | risk-staging-apikey | — |
| **4** | — | — | — | — | — |
| **3** | — | — | — | risk-orders-bruteforce | — |
| **2** | — | — | — | risk-saas-email-rgpd | risk-db-orders-backup |
| **1** | — | — | — | — | — |

## Coûts (total : 1,280.00 EUR/mois)

### Par environnement

| Groupe | Montant mensuel |
|---|---|
| prod | 1,280.00 EUR |

### Par équipe

| Groupe | Montant mensuel |
|---|---|
| platform | 560.00 EUR |
| data | 420.00 EUR |
| bizdev | 300.00 EUR |

### Par nature

| Groupe | Montant mensuel |
|---|---|
| storage | 600.00 EUR |
| compute | 550.00 EUR |
| saas | 130.00 EUR |

## Configurations centralisées

| Config | Composant | Chemin | Statut | Version | Checksum |
|---|---|---|---|---|---|
| `nginx-prod` | `front-web` | `/etc/nginx/nginx.conf` | deployed | 1.4.2 | sha256:1a2b3c4d |
| `api-orders-prod` | `api-orders` | `repos/api-orders/config/prod.yaml` | approved | 2.0.1 | — |
| `cfg-api-orders-staging` | `api-orders-staging` | `repos/api-orders/config/staging.yaml` | review | 2.1.0-draft | — |


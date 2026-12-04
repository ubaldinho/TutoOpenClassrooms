# 01 — Modèle de domaine

L'inventaire est un document YAML racine (`version: 1`) composé de 7 collections.
Tous les identifiants (`id`) sont uniques au sein de leur collection, en `kebab-case`.

## 1. Environnements & équipes

```yaml
environnements: [dev, staging, prod]   # déclaré une fois, référencé ensuite
equipes: [platform, data, bizdev]
```

Chaque composant référence un environnement et une équipe **déclarés** :
c'est un contrôle de cohérence (E011, W012).

## 2. Composant — l'unité centrale

Tout ce qui est déployé et que l'on veut cartographier.

| Attribut | Obligatoire | Description |
|---|---|---|
| `id` | ✅ | identifiant unique (kebab-case) |
| `nom` | ✅ | nom lisible |
| `type` | ✅ | `service`, `api`, `database`, `queue`, `cache`, `storage`, `lb`, `saas`, `script` |
| `environnement` | ✅ | `prod`, `staging`, `dev`… |
| `equipe` | ✅ | équipe responsable (propriétaire) |
| `hebergeur` | — | `aws/eu-west-3`, `onprem/dc-paris`, `gcp/…` |
| `criticite` | ✅ | criticité métier 1 (vitale) → 4 (mineure) |
| `dependances` | — | liste d'`id` de composants (références vérifiées, E002) |
| `description` | — | rôle du composant |
| `tags` | — | étiquettes libres (ex. `[pci-dss, rgpd]`) |
| `api` | — | bloc spécifique si le composant expose une API (§3) |

Le graphe de dépendances est construit à partir de `dependances` et de `flux`.

## 3. Bloc `api` (exposition d'un composant)

| Attribut | Règle |
|---|---|
| `url` | URL d'exposition |
| `spec` | référence OpenAPI (repo/doc) |
| `auth` | `none` / `apikey` / `oauth2` / `mtls` |
| `exposee_publiquement` | `true` si joignable depuis Internet |

**Règles cyber** :
- E009 (erreur) : API publique avec `auth: none`.
- W010 (avertissement) : API publique avec `auth: apikey` — préférer `oauth2`/`mtls`.

## 4. Config — configuration centralisée versionnée

```yaml
configs:
  - id: nginx-prod
    composant: front-web      # composant ciblé (E004 si inconnu)
    chemin: /etc/nginx/nginx.conf
    format: nginx
    version: "1.4.2"          # version du contenu (semver ou hash)
    statut: approved          # draft → review → approved → deployed
    checksum: sha256:ab12…    # empreinte du contenu déployé
    contenu: |                # optionnel : contenu inline
      server { listen 443 ssl; … }
```

Le cycle `draft → review → approved → deployed` est le socle du workflow M2/M3 :
on ne réinjecte dans le parc que du `approved` (contrôle W015 : `deployed`
sans `checksum`).

## 5. Flux — échange entre deux composants

```yaml
flux:
  - id: flux-orders-db
    source: api-orders
    destination: db-orders
    protocole: postgres/tcp
    donnees: "commandes, clients"
    classification: interne   # public | interne | confidentiel | pii
```

Références vérifiées (E003). La classification alimente l'analyse de risque (M4).

## 6. Risque — registre des risques cyber

```yaml
risques:
  - id: risk-orders-bruteforce
    composant: api-orders
    titre: "Force brute sur /login"
    categorie: confidentialite   # confidentialite | integrite | disponibilite | conformite
    probabilite: 3               # 1 (rare) → 5 (quasi certain)
    impact: 4                    # 1 (négligeable) → 5 (catastrophique)
    statut: ouvert               # ouvert | mitige | accepte | ferme
    mesures: ["rate limiting"]   # contrôles existants ou planifiés
    plan: "Activer le rate limiting (EPIC-42)"
```

**Scoring** : `score = probabilite × impact` (1–25).

| Score | Niveau |
|---|---|
| ≤ 4 | `faible` |
| ≤ 9 | `moyen` |
| ≤ 16 | `eleve` |
| > 16 | `critique` |

**Règle de gouvernance** (W013) : un risque `critique` encore `ouvert` sans
`mesures` déclenche un avertissement — il doit être soit mitigé, soit
explicitement accepté avec un plan.

## 7. Coût — modèle économique par composant

```yaml
couts:
  - id: cost-db-orders
    composant: db-orders
    nature: compute          # compute | storage | reseau | licence | saas | humain
    montant_mensuel: 420.00
    devise: EUR
    source: "AWS Cost Explorer 2024-05"   # d'où vient le chiffre
```

`montant_mensuel ≥ 0` (E005). Le rapport agrège par environnement, équipe et nature.

## Vue d'ensemble des règles de validation

| Code | Sévérité | Règle |
|---|---|---|
| E001 | erreur | `id` manquant ou dupliqué dans une collection |
| E002 | erreur | `dependances` référence un composant inconnu |
| E003 | erreur | flux référence un composant inconnu |
| E004 | erreur | risque/config/coût référence un composant inconnu |
| E005 | erreur | coût négatif |
| E006 | erreur | `type` hors énumération |
| E007 | erreur | statut (config ou risque) hors énumération |
| E008 | erreur | `criticite` hors 1–4 / `probabilite`/`impact` hors 1–5 |
| E009 | erreur | API publique sans authentification |
| E011 | erreur | environnement non déclaré |
| W010 | avertissement | API publique en `apikey` |
| W012 | avertissement | composant sans équipe responsable |
| W013 | avertissement | risque critique ouvert sans mesures |
| W014 | avertissement | composant critique métier (1) avec environnement non déclaré en prod |
| W015 | avertissement | config `deployed` sans `checksum` |

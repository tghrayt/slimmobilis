# Décisions d'architecture (ADR)

| N° | Décision | Statut |
|---|---|---|
| [0001](0001-consigner-les-decisions.md) | Consigner les décisions dans des ADR | Accepté |
| [0002](0002-zone-pilote-lyon.md) | Commencer par la Métropole de Lyon | Accepté |
| [0003](0003-monolithe-modulaire-et-moteur-python.md) | Monolithe modulaire .NET, moteur Python et service d'identité | Accepté |
| [0004](0004-ddd-et-hexagonal.md) | DDD et architecture hexagonale | Accepté |
| [0005](0005-source-dvf.md) | DVF géolocalisé comme source des ventes | Accepté |
| [0006](0006-postgresql-postgis.md) | PostgreSQL et PostGIS | Accepté |
| [0007](0007-contrat-rest-openapi.md) | Contrat REST / OpenAPI entre .NET et Python | Accepté |
| [0008](0008-modele-et-validation.md) | Modèle tabulaire et validation temporelle | Accepté |
| [0009](0009-pipeline-et-cycle-de-vie-du-modele.md) | Pipeline Python et modèle versionné | Accepté |
| [0010](0010-affichage-des-comparables.md) | Affichage non identifiant des comparables | Accepté |
| [0011](0011-identite-et-comptes.md) | Identité et comptes utilisateurs (Keycloak) | Accepté |
| [0012](0012-github-actions-et-depot-public.md) | GitHub Actions et dépôt public | Accepté |

**Accepté** : validé explicitement. **Proposé** : recommandé, en attente de validation.

## À écrire plus tard

- Détail des contrôles de CI et de sécurité : avant la tranche verticale
- Orchestration k3s, Helm et GitOps : avant l'industrialisation, après mesure de la VM
- Technologie mobile : après le MVP web

## Ajouter un ADR

Copier [modele.md](modele.md), prendre le numéro suivant et ajouter une ligne ci-dessus. Un ADR accepté ne se réécrit pas : un nouvel ADR le remplace.

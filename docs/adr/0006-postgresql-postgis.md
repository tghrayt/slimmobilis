# 0006. PostgreSQL et PostGIS

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

La recherche de comparables et le calcul par secteur reposent sur des requêtes géographiques. La base doit fonctionner sur la VM et être accessible depuis .NET et Python.

## Décision

Utiliser une instance PostgreSQL avec PostGIS, et un schéma par contexte. .NET y accède avec EF Core et Npgsql.

Les droits sont séparés par usage :

| Données | Pipeline Python | API .NET | Keycloak |
|---|---|---|---|
| Ventes nettoyées | Lecture et écriture | Lecture seule | Aucun accès |
| Estimations sauvegardées | Aucun accès | Lecture et écriture | Aucun accès |
| Comptes (base séparée) | Aucun accès | Aucun accès | Lecture et écriture |

## Alternatives écartées

- **SQL Server :** bonne intégration Microsoft et types géographiques, mais l'édition gratuite utilisable en production est limitée et les autres sont payantes. Reste valable si une base 100 % Microsoft est une exigence.
- **Fichiers seuls :** suffisants pour explorer, pas pour servir les comparables.

## Conséquences

- Pas de coût de licence et des fonctions géographiques complètes.
- Le schéma des ventes nettoyées devient un contrat entre Python et .NET : ses changements doivent être versionnés.
- Sauvegardes et mises à jour restent à notre charge sur la VM.

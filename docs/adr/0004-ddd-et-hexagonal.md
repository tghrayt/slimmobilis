# 0004. DDD et architecture hexagonale

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Le projet vise le DDD, le TDD et une architecture hexagonale. Appliqués partout de la même façon, ils alourdiraient les parties simples.

## Décision

L'effort est proportionné à chaque contexte :

| Partie | Approche |
|---|---|
| Module Estimation (.NET) | Domaine riche, objets-valeurs, ports et adaptateurs |
| Module Données de marché (.NET) | Requêtes de lecture simples derrière un port |
| Module Référentiel géographique (.NET) | Port et adaptateur vers le géocodage IGN |
| Moteur Python | Règles et calcul séparés de FastAPI et du format du modèle |

Le domaine .NET ne dépend d'aucun framework. Ports initiaux : `IPriceEstimator`, `IComparableSales`, `IAddressLocator`.

Le TDD s'applique au domaine, aux cas d'usage et aux règles de nettoyage. Les adaptateurs ont des tests d'intégration. Le modèle suit l'[ADR 0008](0008-modele-et-validation.md).

## Alternatives écartées

- **Architecture en couches classique :** plus simple, mais lie facilement le métier à la base ou au moteur.
- **DDD tactique complet partout :** cérémonie inutile pour de la lecture de données.

## Conséquences

- Le domaine se teste sans base, réseau ni Python.
- Le moteur peut être remplacé par un double de test ou une autre version.
- Il y a davantage d'interfaces et de conversions à maintenir.

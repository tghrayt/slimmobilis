# 0003. Monolithe modulaire .NET et moteur Python

- **Statut :** Accepté, avec ajout du service d'identité
- **Date :** 2026-12-28

## Contexte

L'écosystème Microsoft est privilégié, avec un moteur d'estimation en Python. Le domaine est encore mal connu et ses frontières peuvent bouger.

## Décision

Trois unités déployables côté serveur :

1. **API .NET 10**, monolithe modulaire avec un module par contexte métier. .NET 10 est une version LTS, [supportée jusqu'en novembre 2028](https://dotnet.microsoft.com/platform/support/policy/dotnet-core).
2. **Moteur Python** avec FastAPI, sans état, qui calcule les estimations.
3. **Service d'identité**, qui gère les comptes et l'authentification. La solution est choisie dans l'[ADR 0011](0011-identite-et-comptes.md).

Pour les fonctions métier, le front Angular n'appelle que l'API .NET. Il s'adresse au service d'identité uniquement pour la connexion. Les modules .NET communiquent par des interfaces publiques et n'accèdent pas aux tables des autres.

## Alternatives écartées

- **Un microservice par contexte :** coût d'exploitation élevé sans besoin de montée en charge indépendante.
- **Tout en .NET avec ML.NET :** écosystème de modélisation et d'exploration plus limité qu'en Python.
- **Tout en Python :** contraire à l'objectif d'un socle Microsoft.

## Conséquences

- Un seul appel réseau interne pour calculer une estimation.
- L'identité est isolée du métier et réutilisable par le futur mobile, mais c'est un service de plus à exploiter.
- Un module pourra être extrait plus tard si un besoin réel apparaît.
- Des tests d'architecture doivent vérifier les dépendances entre modules en CI.

# Contrats

[estimator.v1.yaml](estimator.v1.yaml) décrit les échanges entre l'API .NET et le moteur Python ([ADR 0007](../docs/adr/0007-contrat-rest-openapi.md)). C'est la référence : le moteur et son client .NET doivent s'y conformer.

```powershell
.venv\Scripts\python -m pytest contracts
```

## Faire évoluer le contrat

- **Compatible** (champ facultatif en entrée, nouveau champ en sortie) : modifier le fichier et augmenter la version mineure.
- **Incompatible** (champ retiré, renommé, obligatoire ou restreint) : créer `estimator.v2.yaml` et le préfixe `/v2`.

Le client .NET doit ignorer les champs de sortie qu'il ne connaît pas.

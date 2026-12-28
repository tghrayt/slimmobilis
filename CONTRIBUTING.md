# Conventions de travail

## Installation

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
git config core.hooksPath .githooks
```

La dernière commande active les contrôles avant commit. Elle est à refaire après chaque clonage.

## Langue

- Documentation et messages de commit en français
- Code en anglais, avec les termes du [glossaire](docs/glossaire.md)

Le code d'`exploration/` fait exception : il est figé et garde certains noms français.

## Commits et branches

- `main` reste toujours fonctionnelle. Chaque lot est développé sur sa branche.
- Format des messages : `type: description`, avec `feat`, `fix`, `docs`, `test`, `refactor` ou `chore`.
- Une décision structurante s'accompagne d'un [ADR](docs/adr/README.md).

## Développement

- Test d'abord pour les règles métier, les cas d'usage et la préparation des données
- Pas de dépendance de framework dans le domaine .NET
- Aucune adresse dans les journaux ni dans les messages d'erreur

## Ce qui ne doit jamais entrer dans Git

Le dépôt a vocation à devenir public, historique compris :

- secrets et fichiers `.env`
- données DVF, brutes ou nettoyées
- modèles entraînés, car ils embarquent des ventes

Le contrôle avant commit refuse les cas courants. Il ne remplace pas la relecture.

## Tests

```powershell
.venv\Scripts\python -m pytest contracts tools
```

Les tests d'exploration se lancent depuis `exploration/`, voir son [README](exploration/README.md).

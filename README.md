# Slimmobilis

Estimation du prix de vente d'un logement à partir de ses caractéristiques et des ventes publiques DVF. Zone pilote : Métropole de Lyon.

**État :** cadrage et exploration terminés, modèle validé, première version en cours de développement.

- [Cadrage](docs/cadrage.md)
- [Résultats de l'exploration DVF](docs/exploration-dvf.md)
- [Résultats du modèle](docs/modele-resultats.md)
- [Plan de la première version](docs/plan-tranche-verticale.md)
- [Glossaire métier](docs/glossaire.md)
- [Décisions d'architecture](docs/adr/README.md)
- [Code d'exploration](exploration/README.md)
- [Conventions de travail](CONTRIBUTING.md)

## Organisation

| Dossier | Contenu |
|---|---|
| `contracts/` | Contrat OpenAPI entre l'API .NET et le moteur |
| `api/` | API .NET |
| `engine/` | Moteur d'estimation Python |
| `web/` | Application Angular |
| `deploy/` | Exécution locale avec Docker Compose |
| `docs/` | Cadrage, décisions et résultats |
| `exploration/` | Exploration des données, figée après le test final |
| `tools/` | Contrôles avant commit |

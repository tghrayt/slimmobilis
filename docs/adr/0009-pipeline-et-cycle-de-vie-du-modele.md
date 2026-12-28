# 0009. Pipeline Python et modèle versionné

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Le nettoyage de DVF sert à l'entraînement et aux comparables. L'écrire en Python et en .NET créerait des écarts. L'entraînement et la réponse aux utilisateurs ont aussi des rythmes très différents.

## Décision

Le code Python forme un seul paquet avec trois points d'entrée :

1. **Import :** récupère et nettoie DVF, puis écrit les ventes retenues en base.
2. **Entraînement :** produit un modèle et son rapport de qualité.
3. **API :** charge un modèle fixe au démarrage. Elle n'entraîne jamais.

Le nettoyage et la préparation des variables n'existent qu'une fois, dans ce paquet.

Chaque modèle est un artefact immuable accompagné de sa version, du commit, de l'empreinte des données et de ses mesures. Sa mise en service demande une validation humaine. Le réentraînement suit les publications de DVF.

## Alternatives écartées

- **Nettoyage en .NET :** obligerait à réécrire les règles trouvées pendant l'exploration en Python.
- **Entraînement dans l'API :** charge imprévisible et résultats difficiles à reproduire.
- **MLflow dès le départ :** utile plus tard, trop lourd pour un seul modèle.

## Conséquences

- Entraînement et estimation utilisent les mêmes transformations.
- Un retour arrière consiste à redéployer la version précédente.
- Le code exploratoire utile doit passer du notebook au paquet, avec des tests.

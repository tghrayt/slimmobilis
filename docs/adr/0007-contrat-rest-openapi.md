# 0007. Contrat REST / OpenAPI entre .NET et Python

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

L'API .NET appelle le moteur pour chaque estimation. Le message est petit et les deux côtés doivent évoluer sans se casser.

## Décision

Échanger en REST/JSON selon un contrat OpenAPI versionné dans le dépôt, avec un préfixe `/v1`.

- **Entrée :** coordonnées, code commune, type, surface, pièces, terrain. Jamais l'adresse en texte.
- **Voisinage :** déduit des coordonnées par le moteur. C'est un détail du modèle, absent de l'entrée du contrat.
- **Sortie :** bornes, valeur centrale, facteurs, nombre de ventes voisines (même type, 500 m, 12 mois), date des données, version du modèle.
- **Erreurs :** format Problem Details.
- **Résilience :** délai maximal court, nouvelle tentative limitée, puis erreur explicite.

La CI vérifie que les deux côtés respectent le contrat. Le moteur n'est pas exposé publiquement.

## Alternatives écartées

- **gRPC :** plus rapide et fortement typé, mais plus lourd à déboguer pour un gain négligeable à ce volume.
- **File de messages :** inutile, car l'utilisateur attend une réponse immédiate.
- **Modèle ONNX chargé dans .NET :** supprime l'appel réseau, mais fait perdre le moteur Python autonome.

## Conséquences

- Le contrat est lisible et facile à tester.
- Une modification incompatible impose une nouvelle version.

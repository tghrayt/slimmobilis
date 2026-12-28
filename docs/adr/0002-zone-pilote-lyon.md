# 0002. Commencer par la Métropole de Lyon

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Couvrir toute la France dès le départ multiplierait les volumes et les cas particuliers avant d'avoir prouvé la qualité du modèle.

## Décision

Le MVP couvre la Métropole de Lyon (EPCI 200046977, 58 communes) pour les appartements et maisons existants. Toute adresse hors périmètre est refusée.

Le périmètre est une donnée de configuration, pas une condition codée en dur.

## Alternatives écartées

- **France entière :** trop large pour valider rapidement.
- **Paris :** marché atypique et très peu de maisons.
- **Lyon intra-muros :** probablement trop peu de maisons pour évaluer ce type de bien.

## Conséquences

- Les volumes restent traitables sur un poste de développement.
- Les résultats ne prouvent rien pour d'autres villes : chaque extension demandera sa propre validation.
- DVF et le géocodage utilisent les codes d'arrondissement 69381 à 69389, alors que la commune de Lyon a pour code 69123. Le périmètre doit gérer cette correspondance.

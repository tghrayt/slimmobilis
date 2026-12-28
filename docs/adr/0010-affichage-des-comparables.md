# 0010. Affichage non identifiant des comparables

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Montrer des ventes proches rend l'estimation crédible. DVF contient toutefois des données à caractère personnel. [Sa réutilisation](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres/) ne doit permettre ni la réidentification des personnes, ni l'indexation par des moteurs de recherche externes.

## Décision

Un comparable affiche : la rue sans numéro, le type, la surface arrondie à 5 m², le nombre de pièces, le trimestre de vente et le prix arrondi à 5 000 €.

- L'API ne renvoie ni numéro, ni parcelle, ni coordonnées exactes, ni identifiant de mutation.
- La rue n'est affichée que si elle compte au moins 5 ventes du même type dans nos données. Sinon, seule la commune, ou l'arrondissement à Lyon, est affichée.
- Les comparables ne sont accessibles qu'à la suite d'une estimation, sans page publique dédiée ni export.
- Les réponses portent l'en-tête `X-Robots-Tag: noindex` et l'API limite le débit.

## Alternatives écartées

- **Adresse exacte :** plus parlante, mais risque de réidentification.
- **Aucun comparable :** plus sûr, mais l'utilisateur ne peut pas juger l'estimation.

## Conséquences

- L'anonymisation se fait dans l'API et se teste automatiquement.
- Le pipeline doit conserver le nom de la rue avec chaque vente, ce que le code d'exploration ne fait pas encore.
- Les arrondis et le seuil de 5 ventes sont des choix de prudence, pas des seuils légaux.
- Ces mesures réduisent le risque sans garantir la conformité : une relecture juridique est nécessaire avant toute ouverture au public.

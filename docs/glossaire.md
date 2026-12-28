# Glossaire métier

Langage partagé entre le métier, la documentation et le code. La documentation est en français. Le code utilise la colonne « Terme dans le code », en anglais.

## Estimation

| Terme | Terme dans le code | Définition |
|---|---|---|
| Bien | `Property` | Appartement ou maison existant que l'on veut estimer. |
| Demande d'estimation | `EstimationRequest` | Caractéristiques saisies par l'utilisateur, avant calcul. |
| Estimation | `Estimate` | Résultat : fourchette, valeur centrale, confiance, facteurs, date des données et version du modèle. |
| Fourchette | `PriceRange` | Bornes basse et haute entre lesquelles le prix de vente est attendu avec une probabilité annoncée. |
| Valeur centrale | `CentralPrice` | Prix le plus représentatif, situé dans la fourchette. |
| Confiance | `ConfidenceLevel` | Niveau faible, moyen ou élevé, déduit de la largeur de la fourchette et du nombre de ventes voisines. |
| Ventes voisines | `NearbySales` | Ventes du même type à moins de 500 m du bien, sur les 12 derniers mois de données. |
| Facteur d'influence | `PriceFactor` | Contribution d'une caractéristique au prix. Décrit le modèle, pas une cause prouvée. |

## Données de marché

| Terme | Terme dans le code | Définition |
|---|---|---|
| DVF | `Dvf` | Demandes de valeurs foncières : ventes publiées par la DGFiP. |
| Mutation | `Mutation` | Acte transférant la propriété. Peut couvrir plusieurs lots et occuper plusieurs lignes dans DVF. |
| Valeur foncière | `TransactionPrice` | Prix déclaré pour **toute** la mutation, répété sur chacune de ses lignes. |
| Vente retenue | `CleanSale` | Mutation qui respecte toutes les règles de nettoyage : une vente, un seul logement. |
| Dépendance | `Outbuilding` | Cave, garage ou parking vendu avec le logement. |
| Vente comparable | `ComparableSale` | Vente retenue proche du bien par le lieu, le type, la surface et la date. |
| Date des données | `DataAsOf` | Date de la vente la plus récente utilisée par le modèle. À ne pas confondre avec la date de publication. |

## Caractéristiques du bien

| Terme | Terme dans le code | Définition |
|---|---|---|
| Surface réelle bâtie | `BuiltArea` | Surface de DVF, mesurée au sol entre les murs. Utilisée par le modèle. |
| Surface Carrez | `CarrezArea` | Surface privative légale en copropriété, présente seulement sur certaines ventes. |
| Surface habitable | `LivingArea` | Surface que l'utilisateur connaît le plus souvent. Peut différer de la surface réelle bâtie. |
| Pièces principales | `MainRooms` | Séjours et chambres. Cuisine et salle de bains exclues. |
| Surface de terrain | `LandArea` | Terrain vendu avec une maison. |

## Géographie

| Terme | Terme dans le code | Définition |
|---|---|---|
| Périmètre | `CoverageArea` | Zone où l'estimation est autorisée : la Métropole de Lyon. |
| Secteur | `Sector` | Maille de calcul des prix locaux de la baseline : la section cadastrale, ou la commune (l'arrondissement à Lyon) si elle compte trop peu de ventes. |
| Adresse géocodée | `GeocodedAddress` | Adresse reconnue, avec coordonnées et code commune. |
| Code commune | `MunicipalityCode` | Code INSEE. À Lyon, un code par arrondissement : 69381 à 69389. |

## Comptes

| Terme | Terme dans le code | Définition |
|---|---|---|
| Visiteur | `Visitor` | Personne qui utilise l'application sans être connectée. |
| Utilisateur | `User` | Personne connectée. Son compte est géré par Keycloak. |
| Estimation sauvegardée | `SavedEstimate` | Estimation conservée à la demande d'un utilisateur, visible par lui seul. |

## Modèle

| Terme | Terme dans le code | Définition |
|---|---|---|
| Moteur d'estimation | `PriceEstimator` | Service qui calcule le prix. Port côté .NET, réalisé par le service Python. |
| Baseline | `Baseline` | Référence simple à battre : prix/m² médian du secteur × surface. |
| Version du modèle | `ModelVersion` | Identifiant reliant le modèle aux données et au code qui l'ont produit. |
| Erreur médiane | `MdAPE` | Médiane des écarts absolus entre prix estimé et prix réel, en pourcentage. |
| Couverture | `Coverage` | Part des ventes dont le prix réel tombe dans la fourchette. |

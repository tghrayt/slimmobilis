# Plan de la première version de bout en bout

- **Statut :** validé
- **Date :** 2026-12-28
- **Références :** [cadrage](cadrage.md), [ADR](adr/README.md), [résultats du modèle](modele-resultats.md)

## 1. Objectif

Un visiteur saisit une adresse de la Métropole de Lyon et les caractéristiques d'un logement. Il obtient une fourchette de prix, calculée par le vrai modèle, en passant par Angular, l'API .NET et le moteur Python.

### Inclus

- Autocomplétion de l'adresse et contrôle du périmètre
- Formulaire : type, surface, pièces, terrain pour une maison
- Résultat : fourchette, valeur centrale, confiance, facteurs, date des données, avertissement
- Messages clairs : adresse hors zone, saisie invalide, moteur indisponible
- Lancement local par Docker Compose et CI

### Reporté

| Élément | Raison |
|---|---|
| PostgreSQL et module Données de marché | Le moteur embarque les ventes utiles avec le modèle. La base arrive avec les comparables. |
| Comparables, Keycloak, k3s | Étapes suivantes du cadrage |
| Déploiement sur la VM | Étape d'industrialisation |

## 2. Fonctionnement

```mermaid
sequenceDiagram
    actor V as Visiteur
    participant W as Angular
    participant A as API .NET
    participant G as Géocodage IGN
    participant E as Moteur Python
    V->>W: Tape une adresse
    W->>A: Recherche d'adresse
    A->>G: Autocomplétion
    G-->>W: Propositions, via l'API
    V->>W: Choisit l'adresse et décrit le bien
    W->>A: Demande d'estimation
    A->>A: Vérifie le périmètre et les règles
    A->>E: Coordonnées et caractéristiques, sans adresse
    E-->>A: Fourchette, facteurs, version
    A-->>W: Estimation et niveau de confiance
```

## 3. Organisation du dépôt

```text
contracts/    contrat OpenAPI du moteur
api/          solution .NET : hôte, modules Estimation et Géographie, tests
engine/       paquet Python : préparation, entraînement, API FastAPI, tests
web/          application Angular
deploy/       Docker Compose
docs/         cadrage, ADR, résultats
exploration/  code d'exploration, conservé comme référence
```

Les règles de nettoyage et les variables passent d'`exploration/` à `engine/` avec leurs tests. L'exploration reste figée pour garder la trace du test final.

## 4. Contrats

### API publique (.NET)

| Appel | Entrée | Sortie |
|---|---|---|
| `POST /api/addresses/search` | Texte saisi | Propositions : libellé, coordonnées, code commune, dans le périmètre ou non |
| `POST /api/estimates` | Coordonnées, code commune, type, surface, pièces, terrain | Estimation complète |

La recherche utilise `POST` pour que l'adresse n'apparaisse ni dans les URL ni dans les journaux d'accès.

### Moteur (interne)

`POST /v1/estimates`, plus `GET /health`.

```json
{
  "longitude": 4.8357, "latitude": 45.7651, "municipality_code": "69382",
  "property_type": "apartment", "area_m2": 65, "main_rooms": 3
}
```

```json
{
  "low": 230000, "central": 290000, "high": 360000,
  "factors": [{ "code": "neighbourhood_prices", "effect_pct": 12.0 }],
  "nearby_sales": 84, "data_as_of": "2025-12-31", "model_version": "2025.2"
}
```

Ces valeurs sont fictives. Une maison ajoute `land_area_m2`. Le contrat complet est dans [estimator.v1.yaml](../contracts/estimator.v1.yaml). Les facteurs sont regroupés en quatre familles : prix du voisinage, surface et pièces, emplacement, type et terrain.

## 5. Lots de travail

Chaque lot suit le TDD pour les règles métier et se termine par une démonstration.

| Lot | Contenu | Terminé quand |
|---|---|---|
| 0. Socle | Dépôt Git local, dossiers, conventions, détection de secrets, `.gitignore` | Le premier commit ne contient ni donnée DVF ni secret |
| 1. Contrat | OpenAPI du moteur, exemples valides et invalides | Le contrat passe un validateur OpenAPI |
| 2. Moteur | Reprise du code, entraînement, modèle versionné, API FastAPI | Une demande renvoie une fourchette ; les prix correspondent à ceux du code d'exploration |
| 3. API .NET | Module Estimation, module Géographie, adaptateurs IGN et moteur, erreurs | Tests du domaine sans réseau ; tests d'architecture ; panne du moteur gérée |
| 4. Web | Recherche d'adresse, formulaire, résultat, messages d'erreur | Parcours complet utilisable au clavier et sur mobile |
| 5. Assemblage | Docker Compose, test de bout en bout, CI | Une commande lance l'ensemble ; la CI est prête |

Les lots 3 et 4 peuvent avancer avec un faux moteur conforme au contrat.

### Tests principaux

- **Domaine .NET :** règles R1 à R6 du cadrage, ordre des bornes, niveaux de confiance
- **Moteur :** tests existants, mêmes calculs à l'entraînement et à l'estimation, contrat respecté
- **Intégration :** réponses IGN enregistrées, moteur lent, en erreur ou arrêté
- **Bout en bout :** un appartement à Lyon, une maison à Écully, une adresse hors zone, le moteur arrêté

### CI GitHub Actions

Tests et contrôle de style des trois parties, validation du contrat, construction des images sans publication, Trivy. SonarQube Cloud est branché à la publication du dépôt.

La CI utilise un **modèle factice entraîné sur des ventes inventées**, car le vrai modèle ne doit pas entrer dans le dépôt.

## 6. Points d'attention

### Le modèle contient des données DVF

Pour calculer les prix du voisinage, le moteur embarque les ventes nettoyées avec leurs coordonnées. Le fichier du modèle est donc traité comme les données brutes : hors de Git, hors des images Docker publiées, monté au démarrage.

### Position de la parcelle et position de l'adresse

Le modèle a appris avec la position des parcelles, l'application fournira celle des adresses. Au lot 2, l'effet est mesuré sur environ 500 ventes de début 2025, géocodées par l'IGN. Si l'erreur médiane augmente de plus d'un point, on corrige avant de continuer.

### Pierre-Bénite

La commune a fusionné avec Oullins. L'IGN renvoie le code 69149 et l'ancien code 69152. DVF emploie 69152 jusqu'en 2024. Les deux codes doivent être acceptés et leurs ventes regroupées, puis l'effet sur l'erreur vérifié.

### Outils du poste

| Outil | État |
|---|---|
| .NET SDK 10, Python 3.13, Git | Installés |
| Node.js 24 | Installé, compatible avec la version actuelle d'Angular (22) |
| Docker | **Absent**. Nécessaire au lot 5 seulement |
| Espace disque | 17 Go libres sur 238 : juste pour Docker, de la place est à libérer avant le lot 5 |

### Géocodage IGN

L'autocomplétion a été testée et fonctionne. La limite d'usage reste à confirmer auprès de l'IGN : les en-têtes de réponse sont ambigus (`ratelimit-limit: 50`, mais `x-ratelimit-limit-second: 1`). L'API .NET gère donc les refus pour excès d'appels et garde les réponses récentes en mémoire, sans les écrire. L'interface attend trois caractères et une courte pause avant d'appeler. L'adresse saisie est transmise à l'IGN, ce que l'application doit indiquer.

## 7. Décisions validées

| N° | Sujet | Décision |
|---|---|---|
| D1 | Modèle mis en service | Même méthode que le test final, décalée d'un semestre : entraînement jusqu'à mi-2025, calibration sur le second semestre 2025. Sa précision ne sera vérifiable qu'avec les ventes de 2026. |
| D2 | Limites de saisie | Appartement de 9 à 300 m², maison de 20 à 500 m², 1 à 20 pièces, terrain jusqu'à 10 000 m². Refus au-delà. |
| D3 | Niveau de confiance | Fondé sur les ventes du même type à moins de 500 m sur 12 mois et sur la fourchette. **Faible** : moins de 5 ventes ou plus de ± 35 %. **Élevée** : au moins 30 ventes et ± 20 % au plus. **Moyenne** sinon. Seuils à vérifier sur les données au lot 2. |
| D4 | Arrondi | Prix affichés au millier d'euros |
| D5 | Docker | Docker Engine dans Ubuntu (WSL 2), déjà présent sur le poste. Installation au lot 5, avec accord préalable. |

D3 remplace, pour la confiance, la section cadastrale par un rayon : le modèle retenu n'utilise pas la section. Le glossaire et l'ADR 0007 ont été précisés.

## 8. Critères de réussite

1. Une adresse de Lyon donne une fourchette en moins d'une seconde au 95e centile, hors autocomplétion.
2. Une adresse hors périmètre est refusée avec un message clair, sans appel au moteur.
3. Le moteur arrêté produit un message clair, jamais un prix.
4. Aucune adresse n'apparaît dans les journaux.
5. Tous les tests passent en local, et le dépôt ne contient ni donnée DVF ni secret.

## 9. Ce qui demandera un accord explicite

- Installer Docker
- Créer le dépôt GitHub, le rendre public et choisir sa licence
- Créer le compte SonarQube Cloud
- Tout service payant

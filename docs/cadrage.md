# Cadrage de Slimmobilis : estimation immobilière, pilote Métropole de Lyon

- **Statut :** validé
- **Date :** 2026-12-28
- **Voir aussi :** [glossaire](glossaire.md), [décisions d'architecture](adr/README.md)

## 1. Vision

Donner aux particuliers une estimation du prix de vente d'un logement, sous forme de fourchette expliquée et appuyée sur des ventes réelles.

L'estimation est indicative. Elle ne remplace pas l'avis d'un professionnel, et l'interface doit le dire.

## 2. Périmètre du MVP

### Inclus

| Élément | Choix |
|---|---|
| Zone | Métropole de Lyon : 58 communes, dont Lyon et ses 9 arrondissements |
| Biens | Appartements et maisons existants |
| Saisie | Adresse, type de bien, surface, nombre de pièces, surface de terrain (maison) |
| Résultat | Fourchette, valeur centrale, facteurs d'influence, ventes comparables, date des données |
| Canal | Application web Angular |
| Comptes | Facultatifs, pour sauvegarder ses estimations et retrouver son historique ; livrés après la tranche verticale |

### Exclu du MVP

- Logements neufs vendus sur plan, immeubles entiers, locaux commerciaux, terrains nus
- Estimation de loyer
- Export PDF
- Analyse de photos
- Application mobile

### Limites assumées

DVF ne contient ni l'état du bien, ni son style, ni l'étage, ni l'ascenseur, ni l'extérieur. Deux biens identiques sur le papier mais de qualité différente reçoivent la même estimation. La fourchette et un message clair doivent refléter cette limite.

## 3. Parcours principal

1. L'utilisateur saisit une adresse et choisit une proposition de l'autocomplétion.
2. Il renseigne le type, la surface, le nombre de pièces et, pour une maison, le terrain.
3. L'application vérifie que le bien est dans le périmètre.
4. Elle affiche la fourchette, les facteurs et les comparables.

### Règles métier initiales

| N° | Règle |
|---|---|
| R1 | Une adresse hors de la Métropole de Lyon est refusée avec un message explicite, jamais estimée. |
| R2 | Appartement de 9 à 300 m², maison de 20 à 500 m², 1 à 20 pièces, terrain de 10 000 m² au plus. Toute autre valeur est refusée. |
| R3 | La surface de terrain n'est acceptée que pour une maison. |
| R4 | Une estimation comporte toujours une borne basse, une valeur centrale et une borne haute, dans cet ordre. |
| R5 | Une estimation indique toujours la date des données et la version du modèle. |
| R6 | La confiance est faible avec moins de 5 ventes voisines ou une fourchette de plus de ± 35 %, élevée avec au moins 30 ventes et ± 20 % au plus, moyenne sinon. L'interface signale une confiance faible. |
| R7 | Un comparable n'affiche jamais l'adresse exacte ([ADR 0010](adr/0010-affichage-des-comparables.md)). |
| R8 | L'estimation est possible sans compte. Seul un utilisateur connecté peut sauvegarder une estimation, et il ne voit que les siennes. |

## 4. Exigences non fonctionnelles

Les valeurs chiffrées sont des propositions de départ.

| Sujet | Exigence |
|---|---|
| Performance | Réponse en moins d'une seconde au 95e centile, hors autocomplétion |
| Disponibilité | Si le moteur est arrêté, message clair et aucune estimation dégradée silencieuse |
| Vie privée | Sans compte, l'adresse n'est pas conservée. Avec un compte, elle ne l'est que si l'utilisateur sauvegarde l'estimation ; durée limitée, export et suppression possibles. Jamais d'adresse dans les journaux |
| Traçabilité | Modèle, données et code d'entraînement versionnés ensemble |
| Accessibilité | RGAA / WCAG niveau AA visé |
| Observabilité | Journaux structurés, métriques et traces corrélées entre .NET et Python |

## 5. Données

Informations vérifiées le 2026-12-28.

| Source | Usage | À savoir |
|---|---|---|
| [DVF](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres/) (DGFiP) | Référence des ventes | Cinq dernières années, mise à jour en avril et octobre. Contient le premier semestre 2026. |
| [DVF géolocalisé](https://files.data.gouv.fr/geo-dvf/latest/csv/) | Source du MVP | Coordonnées incluses, un fichier par commune. **S'arrête à 2025** : retard d'un semestre sur DVF. |
| [Géocodage Géoplateforme](https://data.geopf.fr/geocodage/search?q=place+bellecour+lyon&limit=1) (IGN) | Autocomplétion, coordonnées | Remplace l'ancienne API Adresse. Quotas à vérifier. |
| [DPE logements existants](https://www.data.gouv.fr/datasets/dpe-logements-existants-depuis-juillet-2021/) (ADEME) | Enrichissement après le MVP | Fournit l'étiquette énergie et la période de construction. Non représentatif de tout le parc. |

DVF interdit que la réutilisation permette de réidentifier des personnes ou que les données soient indexées par des moteurs de recherche externes.

## 6. Architecture cible

```mermaid
flowchart LR
    U[Utilisateur] --> W[Web Angular]
    W --> A[API .NET<br/>monolithe modulaire]
    W -->|Connexion OIDC| K[Keycloak]
    A -.->|Vérifie les jetons| K
    A -->|REST / OpenAPI| E[Moteur Python<br/>FastAPI]
    A --> G[Géocodage IGN]
    A --> D[(PostgreSQL<br/>PostGIS)]
    V[DVF géolocalisé] --> P[Pipeline Python<br/>import et nettoyage]
    P --> D
    D --> T[Entraînement Python]
    T --> M[Modèle versionné]
    M --> E
```

### Contextes métier

| Contexte | Type | Responsabilité | Réalisation |
|---|---|---|---|
| Estimation | Cœur | Valider la demande, produire et expliquer l'estimation | Module .NET, calcul dans le moteur Python |
| Données de marché | Support | Ventes nettoyées et comparables | Pipeline Python en écriture, module .NET en lecture |
| Référentiel géographique | Générique | Adresses, coordonnées, périmètre | Module .NET, adaptateur IGN |
| Identité | Générique | Comptes, connexion, rôles | Keycloak ([ADR 0011](adr/0011-identite-et-comptes.md)) |

## 7. Risques

| Risque | Effet | Réponse |
|---|---|---|
| L'état du bien est absent | Erreur incompressible | Fourchette calibrée, puis enrichissement DPE |
| La surface saisie n'a pas la même définition que celle de DVF | Biais systématique | Aide à la saisie, écart mesuré avec la surface Carrez quand elle existe |
| Le prix est répété sur plusieurs lignes | Prix/m² faux | Regroupement par mutation, règles testées |
| Le marché évolue après la dernière vente connue | Estimation décalée | Date des données affichée, test sur la période la plus récente |
| Peu de maisons ou de ventes dans certains secteurs | Confiance surestimée | Mesure par type et par secteur, règle R6 |
| La VM est trop petite | k3s ou Keycloak instables | Répartition mémoire estimée en section 9, à mesurer avant l'industrialisation ; VM extensible |

## 8. Étapes et critères de sortie

| Étape | Critère de sortie |
|---|---|
| 1. Cadrage | Ce document et les ADR sont validés |
| 2. Exploration | Volumes connus, règles de nettoyage écrites, baseline mesurée, seuil de go/no-go fixé |
| 3. Tranche verticale | Une estimation passe d'Angular au moteur Python, avec CI |
| 4. Amélioration | Modèle au-dessus du seuil, facteurs et comparables affichés |
| 5. Comptes | Connexion par Keycloak, sauvegarde, historique et suppression des données |
| 6. Industrialisation | Déploiement k3s automatisé, supervision, réentraînement |
| 7. Mobile | À cadrer |

**Go/no-go :** le modèle doit nettement battre la baseline, soit le prix/m² médian du secteur multiplié par la surface. Le seuil est fixé pendant l'exploration, avant de regarder le jeu de test final ([ADR 0008](adr/0008-modele-et-validation.md)).

## 9. Cadre du projet

| Sujet | Décision |
|---|---|
| Nom | Slimmobilis |
| Objectif | Portfolio, sans fermer la porte à un produit |
| Public visé | Particuliers |
| Équipe | Une personne |
| Budget | Aucun service payant sans décision explicite |
| CI/CD | GitHub Actions, dépôt public ([ADR 0012](adr/0012-github-actions-et-depot-public.md)) |
| VM | 8 Go de RAM, 250 Go de disque, extensible |

### Utilisation de la VM

8 Go suffisent en principe pour démarrer, avec peu de marge. Répartition indicative, à mesurer :

| Composant | Mémoire estimée |
|---|---|
| Système et k3s | 1,5 à 2 Go |
| Keycloak | 1 à 1,5 Go |
| PostgreSQL | 0,5 à 1 Go |
| API .NET, moteur Python et front | 1 à 1,5 Go |
| Argo CD | 0,5 à 1 Go |
| Supervision | 0,5 à 1 Go |
| **Total** | **5 à 8 Go** |

- L'entraînement du modèle se fait sur le poste de développement, pas sur la VM.
- L'analyse du code se fait hors de la VM.
- Argo CD et la supervision s'ajoutent en dernier, après mesure. La mémoire est augmentée si nécessaire.

## 10. À préciser plus tard

- Nombre de CPU de la VM : avant l'industrialisation
- Quota du géocodage IGN : avant la tranche verticale
- Licence du code : avant la publication du dépôt
- Relecture juridique : avant l'ouverture au public

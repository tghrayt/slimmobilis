# Résultats du modèle

- **Date :** 2026-12-28
- **Protocole :** [ADR 0008](adr/0008-modele-et-validation.md)
- **Détail :** [notebook](../exploration/modele.ipynb)

## Conclusion : go

**Le modèle réussit le test final.** Sur les 8 640 ventes du second semestre 2025, LightGBM se trompe de 11,7 % en médiane contre 15,1 % pour la baseline, soit 22,4 % d'erreur en moins.

## Test final (second semestre 2025)

Exécuté une seule fois, le 2026-12-28, avec la configuration figée ci-dessous. Résultat brut : [test_final.json](../exploration/test_final.json).

| Critère de l'ADR 0008 | Résultat | Verdict |
|---|---|---|
| Au moins 20 % d'erreur en moins que la baseline | 22,4 % | Atteint |
| Meilleur sur les appartements et sur les maisons | 23,5 % et 16,2 % de gain | Atteint |
| Prix réel dans la fourchette pour 75 à 85 % des ventes | 79,5 % | Atteint |

| Biens | Ventes | Baseline | Modèle | À moins de 20 % du prix | Largeur de la fourchette |
|---|---|---|---|---|---|
| Ensemble | 8 640 | 15,1 % | 11,7 % | 73,6 % | ± 24 % |
| Appartements | 7 234 | 14,7 % | 11,3 % | 75,5 % | ± 23 % |
| Maisons | 1 406 | 17,5 % | 14,7 % | 63,9 % | ± 29 % |

Le modèle sous-estime les prix de 2,8 % en médiane sur cette période. Ce point est à surveiller à chaque réentraînement.

Le second semestre 2025 ne peut plus servir de test. Tout futur modèle devra être jugé sur des ventes plus récentes.

## Choix du modèle (2021–2024)

Erreur médiane, chaque semestre étant prédit avec les seules ventes antérieures :

| Modèle | 2e sem. 2023 | 1er sem. 2024 | 2e sem. 2024 | Moyenne |
|---|---|---|---|---|
| Baseline | 15,14 % | 16,18 % | 15,47 % | 15,59 % |
| CatBoost | 11,63 % | 11,92 % | 12,00 % | 11,85 % |
| LightGBM | 11,56 % | 12,07 % | 11,94 % | 11,86 % |

Les deux modèles sont à égalité. LightGBM est choisi pour sa rapidité d'entraînement. Les autres réglages essayés donnaient des résultats équivalents, à moins de 0,1 point près.

## Mesure sur le premier semestre 2025

| Biens | Ventes | Baseline | Modèle | Gain | À moins de 20 % du prix |
|---|---|---|---|---|---|
| Ensemble | 7 557 | 14,7 % | 11,6 % | 21,3 % | 73,3 % |
| Appartements | 6 366 | 14,4 % | 11,2 % | 22,4 % | 74,7 % |
| Maisons | 1 191 | 16,7 % | 13,9 % | 16,6 % | 65,4 % |

Compte tenu du nombre de ventes, le gain global se situe entre 19 % et 24 % (intervalle à 95 %). Cet intervalle ne tient pas compte d'un éventuel changement de marché.

## Fourchette

Calibrée sur le premier trimestre 2025 et vérifiée sur le deuxième :

| Biens | Prix réel dans la fourchette | Largeur médiane |
|---|---|---|
| Ensemble | 81,3 % | ± 24 % |
| Appartements | 80,9 % | ± 23 % |
| Maisons | 83,4 % | ± 30 % |

La couverture respecte l'objectif de 75 à 85 %. La fourchette reste large : pour un bien estimé à 300 000 €, elle va typiquement d'environ 230 000 à 370 000 €. C'est en partie le prix de l'absence d'information sur l'état du bien.

## Fonctionnement

Le modèle prédit l'écart entre le bien et le niveau récent du marché, puis en déduit un prix. Il utilise uniquement les champs prévus dans le contrat d'API et les ventes connues à la date d'estimation. Les prix des ventes du même immeuble et du voisinage ont apporté le dernier gain notable.

## Limites

- Les coordonnées de DVF sont celles de la parcelle, alors que l'application utilisera celles de l'adresse. L'effet de cet écart n'est pas mesuré.
- Le modèle a besoin des ventes voisines pour répondre : le moteur devra embarquer ces données avec le modèle.
- Les maisons restent nettement moins bien estimées que les appartements.

## Configuration figée du test final

- Modèle : `lightgbm()` dans [models.py](../exploration/models.py), entraîné sur les ventes antérieures à 2025
- Fourchette : quantiles 10 % et 90 %, marge calibrée sur le premier semestre 2025, par type de bien
- Test : ventes du second semestre 2025, avec les ventes connues au 1er juillet 2025 comme historique

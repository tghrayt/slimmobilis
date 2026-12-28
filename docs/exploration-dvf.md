# Résultats de l'exploration DVF

- **Date :** 2026-12-28
- **Données :** DVF géolocalisé 2021–2025, Métropole de Lyon
- **Détail :** [notebook](../exploration/exploration_dvf.ipynb)

## Conclusion

Les volumes suffisent pour entraîner un modèle. La baseline se trompe de **14,7 % en médiane** : c'est le score à battre.

## Volumes

Sur 128 052 mutations, **84 883 ventes sont retenues**, dont environ 16 % de maisons.

| Règle, dans l'ordre d'application | Mutations écartées |
|---|---|
| Nature autre que « Vente » (sur plan, échange…) | 14 138 |
| Plusieurs dispositions | 62 |
| Local d'activité inclus | 8 465 |
| Aucun logement (terrain, garage…) | 15 448 |
| Plusieurs logements | 3 048 |
| Donnée essentielle manquante | 1 369 |
| Prix/m² hors bornes | 639 |

## Baseline

Prix/m² médian de la section cadastrale sur les 12 derniers mois, multiplié par la surface. Une section de moins de 5 ventes utilise la médiane de la commune ou de l'arrondissement.

Les paramètres ont été choisis sur le second semestre 2024, puis la baseline a été mesurée sur le premier semestre 2025.

| Biens | Ventes | Erreur médiane | À moins de 10 % | À moins de 20 % |
|---|---|---|---|---|
| Ensemble | 7 557 | 14,7 % | 35,1 % | 63,3 % |
| Appartements | 6 366 | 14,4 % | 35,9 % | 64,5 % |
| Maisons | 1 191 | 16,7 % | 30,9 % | 56,7 % |

## Enseignements

1. **La localisation fine compte.** La section cadastrale donne 15,5 % d'erreur contre 17,6 % pour la commune, sur la période de réglage.
2. **L'historique ancien biaise la baseline.** Les prix ont baissé depuis 2022 : utiliser 24 mois ou plus surestime d'environ 8 % sur la période de réglage. Le modèle devra tenir compte de la date.
3. **La surface a un effet non linéaire.** La baseline sous-estime les logements de moins de 30 m² de 9 % et surestime ceux de 120 m² ou plus de 8 % en médiane. Un modèle peut corriger cela.
4. **La surface Carrez est proche de la surface DVF** : 0,4 % d'écart médian. Mais 10 % des appartements ont un écart supérieur à 10 %.
5. **Certaines communes ont peu de ventes.** Neuf ont moins de 30 ventes d'appartements en quatre ans et demi, et cinq moins de 30 ventes de maisons.

## Limites

- DVF ne fournit pas d'identifiant de logement : la déduplication est déduite des parcelles et natures de culture. Le nombre de dépendances est approximatif.
- Une mutation qui s'étend hors de la métropole n'est vue que partiellement.
- Les erreurs de prix qui restent dans les bornes ne sont pas détectées.
- Dans le notebook, les résultats par tranche de prix réel accentuent mécaniquement l'erreur aux extrêmes. Ils décrivent la baseline sans expliquer sa cause.

## Jeu de test

Le second semestre 2025 (7 234 appartements, 1 406 maisons) n'a servi ni à régler ni à mesurer la baseline. Il attend le modèle. Le seuil à atteindre est fixé dans l'[ADR 0008](adr/0008-modele-et-validation.md).

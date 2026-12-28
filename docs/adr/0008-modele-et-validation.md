# 0008. Modèle tabulaire et validation temporelle

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Les données sont tabulaires et géographiques. Le résultat doit être une fourchette expliquée. Un découpage aléatoire mélangerait passé et futur et donnerait une performance trop optimiste.

## Décision

1. Mesurer d'abord la **baseline** : prix/m² médian du secteur × surface.
2. Comparer LightGBM et CatBoost à cette baseline.
3. Produire une fourchette visant 80 % de couverture, calibrée sur des ventes non utilisées pour l'entraînement.
4. Expliquer les prix avec des valeurs SHAP.

Découpage :

| Usage | Période |
|---|---|
| Entraînement, réglage et choix du modèle, par validation temporelle interne | 2021 à 2024 |
| Calibration de la fourchette | Premier semestre 2025 |
| Test final, utilisé une seule fois | Second semestre 2025 |

Les statistiques de secteur sont calculées uniquement sur les ventes antérieures à celle évaluée.

Mesures suivies : erreur médiane, part des estimations à moins de 10 % et de 20 % du prix réel, couverture et largeur de la fourchette. Elles sont détaillées par type de bien, secteur et gamme de prix.

### Seuil de go/no-go

Fixé le 2026-12-28, avant toute évaluation sur le jeu de test.

La [baseline](../exploration-dvf.md) a une erreur médiane de 14,7 % au premier semestre 2025. Sur le jeu de test, le modèle doit :

1. réduire l'erreur médiane d'au moins **20 %** par rapport à la baseline recalculée sur les mêmes ventes, soit environ 11,8 % si elle reste à 14,7 % ;
2. faire mieux que la baseline pour les appartements **et** pour les maisons ;
3. avoir une fourchette dont la couverture est comprise entre 75 % et 85 %.

### En cas d'échec

1. Enrichir les données avec le DPE : étiquette énergie et période de construction.
2. Évaluer le nouveau modèle sur le premier semestre 2026, une fois ces ventes disponibles. Le second semestre 2025 ne sert plus de test.

## Alternatives écartées

- **LLM :** inadapté à la prédiction d'un prix calibré et reproductible.
- **Réseau de neurones :** plus complexe, sans avantage attendu à ce volume.
- **Régression linéaire :** utile comme repère, mais capture mal les effets de quartier.

## Conséquences

- La CI teste la qualité du modèle par des seuils, en plus des tests unitaires.
- Les modèles à base d'arbres n'extrapolent pas une tendance de prix : l'estimation vaut à la date des données.
- Les facteurs SHAP décrivent le modèle, pas des causes. L'interface doit employer un vocabulaire prudent.

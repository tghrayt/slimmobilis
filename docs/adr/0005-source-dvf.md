# 0005. DVF géolocalisé comme source des ventes

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Le modèle a besoin de prix de vente réels. DVF est public, gratuit et couvre Lyon, sans information sur l'état ou le style du bien.

La version géolocalisée ajoute les coordonnées et un fichier par commune. Au 2026-12-28, elle s'arrête à 2025 alors que DVF brut contient le premier semestre 2026.

## Décision

Utiliser DVF géolocalisé, millésimes 2021 à 2025. Chaque import conserve la date de récupération et l'empreinte des fichiers.

Règles de nettoyage, précisées et testées pendant l'[exploration](../exploration-dvf.md) :

1. Regrouper les lignes par `id_mutation`.
2. Garder la nature « Vente » et exclure notamment les ventes sur plan.
3. Garder les mutations portant sur un seul logement, avec dépendances éventuelles.
4. Exclure les mutations contenant un local d'activité.
5. Dédupliquer les lignes répétées pour un même local, par exemple selon la nature de culture.
6. Exclure les ventes sans prix, surface, pièces ou coordonnées, et celles à plusieurs dispositions.
7. Écarter les prix/m² hors bornes : 750 à 13 000 €/m² pour un appartement, 750 à 15 000 €/m² pour une maison.

Le nombre de ventes écartées par chaque règle est mesuré et publié.

## Alternatives écartées

- **DVF brut :** plus récent d'un semestre, mais impose de géocoder les ventes. À reconsidérer si ce retard pénalise le modèle.
- **Annonces immobilières :** prix demandés et non prix de vente, avec des contraintes juridiques sur la collecte.

## Conséquences

- L'erreur due à l'état du bien ne peut pas être supprimée.
- Chaque publication de DVF remplace les fichiers précédents : il faut archiver les fichiers utilisés pour reproduire un entraînement.
- La réutilisation impose des précautions sur la vie privée ([ADR 0010](0010-affichage-des-comparables.md)).

## Sources

- [DVF sur data.gouv.fr](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres/)
- [Fichiers DVF géolocalisés](https://files.data.gouv.fr/geo-dvf/latest/csv/)

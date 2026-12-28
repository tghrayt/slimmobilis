# 0001. Consigner les décisions dans des ADR

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Le projet doit être documenté et ses choix compréhensibles dans la durée.

## Décision

Chaque décision structurante fait l'objet d'un fichier Markdown court dans `docs/adr`, versionné avec le code et relu dans la même pull request que le changement concerné.

## Alternatives écartées

- **Wiki séparé :** se désynchronise du code.
- **Un seul document d'architecture :** perd l'historique et les raisons des choix.

## Conséquences

- L'historique des choix reste lisible.
- Il faut de la discipline : seules les décisions coûteuses à changer méritent un ADR.

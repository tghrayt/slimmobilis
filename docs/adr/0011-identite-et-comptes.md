# 0011. Identité et comptes utilisateurs

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

L'application a besoin de comptes et d'authentification. L'[ADR 0003](0003-monolithe-modulaire-et-moteur-python.md) prévoit un service d'identité séparé. Il reste à choisir la solution.

Mots de passe, réinitialisation, double authentification et sessions sont des sujets sensibles où une erreur coûte cher.

## Décision

Utiliser **Keycloak**, hébergé sur la VM, avec le protocole standard OpenID Connect.

- **Keycloak** gère l'inscription, la connexion, les mots de passe, la double authentification et les rôles.
- **L'API .NET** vérifie les jetons et porte les autorisations métier. Elle ne voit jamais les mots de passe.
- **Les données métier liées à un compte**, comme l'historique, restent dans l'API .NET, rattachées à l'identifiant de l'utilisateur.
- **Le moteur Python** ne connaît pas les utilisateurs.

L'estimation reste possible sans compte. Le compte ajoute la sauvegarde et l'historique. Il est développé après la première tranche verticale.

## Alternatives écartées

- **Service .NET maison (ASP.NET Core Identity et OpenIddict) :** reste dans l'écosystème Microsoft et très formateur, mais la sécurité et la maintenance sont à notre charge.
- **Microsoft Entra External ID :** service géré, intégré à l'écosystème Microsoft, mais dépendant du cloud et d'une tarification externe.

## Conséquences

- La même identité servira au web et au mobile.
- Keycloak est un composant Java de plus à héberger, sauvegarder et mettre à jour. Son besoin en mémoire doit être vérifié sur la VM.
- Stocker des comptes et un historique d'adresses crée des obligations RGPD : information, durée de conservation, export et suppression. Sans compte, aucune adresse n'est conservée.

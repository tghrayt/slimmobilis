# 0012. GitHub Actions et dépôt public

- **Statut :** Accepté
- **Date :** 2026-12-28

## Contexte

Le projet est un portfolio mené par une seule personne, sans service payant. Il faut une CI/CD avec tests et analyse du code.

## Décision

Héberger le code dans un **dépôt GitHub public** et utiliser **GitHub Actions**, avec les machines standard fournies par GitHub.

Le détail des contrôles sera fixé avant la tranche verticale. Base de travail : tests .NET, Python et Angular, SonarQube Cloud pour l'analyse du code, Trivy pour les vulnérabilités.

## Alternatives écartées

- **Azure DevOps :** plus proche de l'écosystème Microsoft et gratuit jusqu'à 5 utilisateurs, mais moins visible pour un portfolio.
- **Dépôt GitHub privé :** quota mensuel de CI et code non consultable.
- **SonarQube sur la VM :** trop gourmand pour une VM de 8 Go.

## Conséquences

- La CI et SonarQube Cloud sont gratuits pour un projet public, selon les offres constatées le 2026-12-28.
- Tout l'historique Git est visible : aucun secret, aucune donnée DVF brute et aucune adresse ne doivent y entrer, même temporairement. La détection de secrets est activée avant la première publication.
- La VM ne sert pas de machine d'exécution pour la CI : sur un dépôt public, une contribution externe pourrait y exécuter du code.
- Le code est consultable par tous. Une licence doit être choisie avant la publication.

## Sources

- [Facturation de GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [Offres SonarQube Cloud](https://docs.sonarsource.com/sonarqube-cloud/administering-sonarcloud/managing-subscription/subscription-plans)

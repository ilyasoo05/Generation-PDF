# Generation-PDF

Projet Django pour téléverser des fichiers Excel, générer des rapports et exporter en PDF.

## Structure
- `excel_reporter/` – Projet Django (settings, urls, wsgi/asgi)
- `accounts/` – Authentification, inscriptions et tableau de bord
- `reports/` – Modèles, formulaires et vues liés aux rapports et PDF
- `media/` – Fichiers générés (ignorés par Git)
- `static/` – Fichiers statiques

## Démarrage rapide
1. Créez un environnement virtuel et activez‑le.
2. Installez les dépendances nécessaires.
3. Appliquez les migrations et créez un superutilisateur si besoin.
4. Lancez le serveur de développement.

> Remarque: Ajoutez un fichier `.env` (non versionné) pour les secrets et configurations locales.

## Déploiement sur GitHub
Ce dépôt est initialisé. Après avoir configuré votre identité Git (nom et e‑mail), validez et poussez:
- `git add .`
- `git commit -m "Initial commit"`
- `git push origin main`

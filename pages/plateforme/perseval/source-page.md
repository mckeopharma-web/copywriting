---
title: Perseval
sidebar_label: Présentation
slug: /plateforme/perseval
description: Examiner un message, une publication ou une image suspecte, rassembler des preuves candidates et préparer une réponse.
---

# Perseval

> Perseval aide à examiner un contenu douteux : arnaque, désinformation, affirmation juridique. Il signale ce qu'il a repéré, montre **le passage exact** qui l'a déclenché, et cherche des sources à vérifier. **Une prédiction n'est pas une preuve.**

| | |
|---|---|
| **Adresse** | [`app.mickael-umt.com/perseval/`](https://app.mickael-umt.com/perseval/) |
| **Accès** | Public, sans compte, avec une limite d'usage par visiteur |
| **Serveur MCP** | `https://app.mickael-umt.com/perseval/mcp` : public, aucune connexion |
| **Domaines** | Vérifiabilité, IA & data |
| **Langues analysées** | Français et anglais |

![Accueil de Perseval](/img/apps/perseval/01-accueil.png)

*L'accueil de Perseval (instance de démonstration).*

## Ce que vous pouvez faire

| Besoin | Où aller |
|---|---|
| Faire votre premier essai | [Prise en main](prise-en-main.md) |
| Vérifier un message, une annonce ou un e-mail suspect | [Analyser un contenu](analyser.md) |
| Repérer des techniques de désinformation et préparer une réponse | [Désinformation et contre-mesures](desinformation.md) |
| Confronter une affirmation à des textes de référence | [Référence juridique](juridique.md) |
| Consulter la fiche d'un créateur ou d'une entreprise | [Marketplace et scores de confiance](marketplace.md) |
| Garder et reprendre vos analyses | [Dossiers, historique et sauvegarde](dossiers.md) |
| Brancher un assistant | [Outils MCP](mcp.md) |
| Voir des situations concrètes | [Cas d'usage](cas-usage.md) |
| Résoudre un problème | [Dépannage](depannage.md) |

## Comment une analyse se déroule

```mermaid
flowchart LR
  A[Texte, image ou lien] --> B[Découpage en passages]
  B --> C[Modules d'analyse : arnaque, désinformation, juridique]
  C --> D[Constats : passage cité, gravité, confiance, règle ou modèle]
  D --> E[Sources candidates]
  E --> F[Votre jugement]
  F --> G[Réponse ou signalement, à votre initiative]
```

Chaque constat indique **qui l'a décidé** (une règle ou un modèle de langage), sa **gravité**, sa **confiance**, le passage concerné et une explication. Perseval ne publie rien et n'envoie rien : la suite vous appartient.

## Les écrans

| Écran | Rôle |
|---|---|
| Accueil | Assistant de discussion qui oriente vers la bonne analyse. |
| `checker` | Formulaire simple, avec images. |
| `analyze` | Atelier d'analyse : saisie, modules, constats et inspecteur. |
| `red-team` / `blue-team` | Techniques utilisées par le message, puis façons d'y répondre. |
| `evidence` | Recherche de sources pour une affirmation. |
| `history` / `espace` | Vos analyses et votre espace. |
| `marketplace`, `alternatives` | Fiches, scores et solutions de remplacement. |

## Ce qui est en préparation

Une version **avec compte** existe dans le code source et n'est pas publiée : les analyses et les recherches de preuves seraient alors rattachées à un compte et décomptées d'un quota. Aujourd'hui, tout est ouvert sans compte, avec une limite par visiteur.

## Accès anticipé

![Formulaire d'accès anticipé](/img/apps/perseval/16-acces-anticipe.png)

*Early access : la liste d'attente, avec consentement explicite.*

## Voir aussi

- [Toutes les applications publiques](../publiques.md)
- [Vue d'ensemble des applications](../index.md)
- [Brancher un assistant](../brancher-un-assistant.md)
- [Preuves : réalisations, parcours et certificats](../../visiteurs/preuves.md)

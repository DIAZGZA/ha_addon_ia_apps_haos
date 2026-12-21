<p align="center"><img src="../ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="460"></p>

# IA Apps HAOS/HACS

> Langues : [Español](../README.md) · [English](README.en.md) · **Français** · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Português](README.pt.md)

Un **chat IA en local** (via [Ollama](https://ollama.com)) pour **créer et maintenir des Apps
Home Assistant OS et des dépôts HACS**. Il agit comme un architecte senior : il conçoit,
débogue et documente les dépôts, et génère **icônes, README/DOCS multilingues et boutons
d'installation**.

[![Add repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2Fha_addon_ia_apps_haos)

## Fonctionnalités

- 🤖 **Panneau de chat intégré (ingress)** dans Home Assistant.
- 🧠 **100 % local** avec Ollama (sans cloud, sans clé API).
- 🏗️ Prompt système d'**architecte HAOS/HACS** avec les règles de génération de dépôts.
- 🖥️ **Deux modes** pour ne pas surcharger HAOS : direct vers Ollama (`ollama_url`), ou
  délégation à un **serveur sur une VM** (`server_url`) — voir un dépôt séparé.

## Installation (App Home Assistant)

1. Cliquez sur le bouton ci-dessus, ou ajoutez le dépôt dans
   **Paramètres → Modules → Boutique → ⋮ → Dépôts** :
   `https://github.com/DIAZGZA/ha_addon_ia_apps_haos`
2. Installez **IA Apps HAOS/HACS**, configurez-le et démarrez-le.
3. Il faut un serveur **Ollama** avec un modèle téléchargé (ex. `qwen2.5-coder:7b`).

Voir [`ia_apps_haos/DOCS.md`](../ia_apps_haos/DOCS.md) pour toutes les options.

## Serveur sur une VM (Proxmox)

Pour épargner les ressources de Home Assistant, exécutez le backend sur une VM et connectez
l'App avec `server_url`. Voir un dépôt séparé.

## Licence

MIT © DIAZGZA

<p align="center"><img src="../ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="460"></p>

# IA Apps HAOS/HACS

> Languages: [Español](../README.md) · **English** · [Français](README.fr.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · [Português](README.pt.md)

A **local AI chat** (via [Ollama](https://ollama.com)) to **build and maintain Home Assistant
OS Apps and HACS repositories**. It acts as a senior architect: it designs, debugs and
documents repos, and generates **icons, multilingual README/DOCS and install buttons**.

[![Add repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2Fha_addon_ia_apps_haos)

## Features

- 🤖 **Built-in chat panel (ingress)** in Home Assistant.
- 🧠 **Fully local** with Ollama (no cloud, no API key).
- 🏗️ **HAOS/HACS architect** system prompt including repo-generation guidelines.
- 🖥️ **Two modes** so HAOS is not overloaded: direct to Ollama (`ollama_url`), or delegating
  to a **server on a VM** (`server_url`) — see a separate repository.

## Installation (Home Assistant App)

1. Click the button above, or add the repository under
   **Settings → Add-ons → Store → ⋮ → Repositories**:
   `https://github.com/DIAZGZA/ha_addon_ia_apps_haos`
2. Install **IA Apps HAOS/HACS**, configure and start it.
3. You need an **Ollama** server with a downloaded model (e.g. `qwen2.5-coder:7b`).

See [`ia_apps_haos/DOCS.md`](../ia_apps_haos/DOCS.md) for all options.

## Server on a VM (Proxmox)

To keep AI off Home Assistant's resources, run the backend on a VM and connect the App with
`server_url`. See a separate repository.

## License

MIT © DIAZGZA

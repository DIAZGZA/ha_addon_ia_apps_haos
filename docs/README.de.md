<p align="center"><img src="../ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="460"></p>

# IA Apps HAOS/HACS

> Sprachen: [Español](../README.md) · [English](README.en.md) · [Français](README.fr.md) · [Italiano](README.it.md) · **Deutsch** · [Português](README.pt.md)

Ein **lokaler KI-Chat** (über [Ollama](https://ollama.com)) zum **Erstellen und Pflegen von
Home-Assistant-OS-Apps und HACS-Repositorys**. Er agiert als Senior-Architekt: entwirft,
debuggt und dokumentiert Repos und erzeugt **Icons, mehrsprachige README/DOCS und
Installations-Buttons**.

[![Add repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2Fha_addon_ia_apps_haos)

## Funktionen

- 🤖 **Integriertes Chat-Panel (Ingress)** in Home Assistant.
- 🧠 **Komplett lokal** mit Ollama (keine Cloud, kein API-Key).
- 🏗️ **HAOS/HACS-Architekt**-System-Prompt inkl. Richtlinien zur Repo-Erstellung.
- 🖥️ **Zwei Modi**, damit HAOS nicht überlastet wird: direkt zu Ollama (`ollama_url`) oder
  Delegation an einen **Server auf einer VM** (`server_url`) — siehe ein separates Repository.

## Installation (Home-Assistant-App)

1. Auf den Button oben klicken oder das Repository unter
   **Einstellungen → Add-ons → Store → ⋮ → Repositorys** hinzufügen:
   `https://github.com/DIAZGZA/ha_addon_ia_apps_haos`
2. **IA Apps HAOS/HACS** installieren, konfigurieren und starten.
3. Du brauchst einen **Ollama**-Server mit heruntergeladenem Modell (z. B. `qwen2.5-coder:7b`).

Alle Optionen in [`ia_apps_haos/DOCS.md`](../ia_apps_haos/DOCS.md).

## Server auf einer VM (Proxmox)

Damit die KI keine Ressourcen von Home Assistant verbraucht, das Backend auf einer VM
ausführen und die App über `server_url` verbinden. Siehe ein separates Repository.

## Lizenz

MIT © DIAZGZA

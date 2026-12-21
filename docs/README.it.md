<p align="center"><img src="../ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="460"></p>

# IA Apps HAOS/HACS

> Lingue: [Español](../README.md) · [English](README.en.md) · [Français](README.fr.md) · **Italiano** · [Deutsch](README.de.md) · [Português](README.pt.md)

Una **chat IA in locale** (tramite [Ollama](https://ollama.com)) per **creare e mantenere App
di Home Assistant OS e repository HACS**. Agisce come un architetto senior: progetta, corregge
e documenta i repo e genera **icone, README/DOCS multilingua e pulsanti di installazione**.

[![Add repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2Fha_addon_ia_apps_haos)

## Caratteristiche

- 🤖 **Pannello di chat integrato (ingress)** in Home Assistant.
- 🧠 **100% locale** con Ollama (senza cloud, senza API key).
- 🏗️ System prompt da **architetto HAOS/HACS** con le linee guida di generazione dei repo.
- 🖥️ **Due modalità** per non sovraccaricare HAOS: diretto a Ollama (`ollama_url`) o delega a
  un **server su una VM** (`server_url`) — vedi un repository separato.

## Installazione (App di Home Assistant)

1. Premi il pulsante qui sopra oppure aggiungi il repository in
   **Impostazioni → Componenti aggiuntivi → Store → ⋮ → Repository**:
   `https://github.com/DIAZGZA/ha_addon_ia_apps_haos`
2. Installa **IA Apps HAOS/HACS**, configuralo e avvialo.
3. Serve un server **Ollama** con un modello scaricato (es. `qwen2.5-coder:7b`).

Vedi [`ia_apps_haos/DOCS.md`](../ia_apps_haos/DOCS.md) per tutte le opzioni.

## Server su una VM (Proxmox)

Per non consumare risorse di Home Assistant, esegui il backend su una VM e collega l'App con
`server_url`. Vedi un repository separato.

## Licenza

MIT © DIAZGZA

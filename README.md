<p align="center">
  <img src="ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="460">
</p>

# IA Apps HAOS/HACS

> Idiomas: **Español** · [English](docs/README.en.md) · [Français](docs/README.fr.md) · [Italiano](docs/README.it.md) · [Deutsch](docs/README.de.md) · [Português](docs/README.pt.md)

Chat de **IA en local** (vía [Ollama](https://ollama.com)) para **crear y mantener Apps de
Home Assistant OS y repositorios HACS**. Actúa como un arquitecto senior: diseña, depura y
documenta repos, y genera **iconos, README/DOCS multilenguaje y botones de instalación**.

[![Add repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2Fha_addon_ia_apps_haos)

## Características

- 🤖 **Chat con panel integrado (ingress)** en Home Assistant.
- 🧠 **100% local** con Ollama (sin nube, sin API key).
- 🏗️ System prompt de **arquitecto HAOS/HACS** con las pautas de generación de repos.
- 🖥️ **Dos modos** para no saturar HAOS:
  - Directo a Ollama (`ollama_url`), o
  - Delegando en un **servidor en una VM** (`server_url`) — el despliegue en la VM se gestiona
    en un repositorio aparte.
- 🔒 Opción `system_prompt_extra` para añadir **tus instrucciones privadas** sin publicarlas.

## Instalación (App de Home Assistant)

1. Pulsa el botón de arriba o añade el repositorio en
   **Ajustes → Complementos → Tienda → ⋮ → Repositorios**:
   `https://github.com/DIAZGZA/ha_addon_ia_apps_haos`
2. Instala **IA Apps HAOS/HACS**, configúralo y arráncalo.
3. Necesitas un servidor **Ollama** con un modelo descargado (p. ej. `qwen2.5-coder:7b`).

Consulta [`ia_apps_haos/DOCS.md`](ia_apps_haos/DOCS.md) para todas las opciones.

## Servidor en una VM (Proxmox)

Para que la IA no consuma recursos de Home Assistant, puedes ejecutar el backend en una VM y
conectar la App con `server_url: "http://IP_VM:8099"`. El despliegue del servidor (Docker
Compose, script automático de Proxmox y manual PDF) se gestiona en un **repositorio aparte**.

## Licencia

MIT © DIAZGZA

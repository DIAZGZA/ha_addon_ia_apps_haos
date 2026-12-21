<p align="center"><img src="../ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="460"></p>

# IA Apps HAOS/HACS

> Idiomas: [Español](../README.md) · [English](README.en.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Deutsch](README.de.md) · **Português**

Um **chat de IA local** (via [Ollama](https://ollama.com)) para **criar e manter Apps do Home
Assistant OS e repositórios HACS**. Atua como arquiteto sénior: desenha, depura e documenta
repos e gera **ícones, README/DOCS multilíngue e botões de instalação**.

[![Add repository to my Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2Fha_addon_ia_apps_haos)

## Funcionalidades

- 🤖 **Painel de chat integrado (ingress)** no Home Assistant.
- 🧠 **100% local** com Ollama (sem nuvem, sem API key).
- 🏗️ System prompt de **arquiteto HAOS/HACS** com as diretrizes de geração de repos.
- 🖥️ **Dois modos** para não sobrecarregar o HAOS: direto ao Ollama (`ollama_url`) ou
  delegando num **servidor numa VM** (`server_url`) — ver um repositório separado.

## Instalação (App do Home Assistant)

1. Clica no botão acima ou adiciona o repositório em
   **Definições → Add-ons → Loja → ⋮ → Repositórios**:
   `https://github.com/DIAZGZA/ha_addon_ia_apps_haos`
2. Instala o **IA Apps HAOS/HACS**, configura e inicia.
3. Precisas de um servidor **Ollama** com um modelo descarregado (ex. `qwen2.5-coder:7b`).

Vê [`ia_apps_haos/DOCS.md`](../ia_apps_haos/DOCS.md) para todas as opções.

## Servidor numa VM (Proxmox)

Para não consumir recursos do Home Assistant, executa o backend numa VM e liga a App com
`server_url`. Vê um repositório separado.

## Licença

MIT © DIAZGZA

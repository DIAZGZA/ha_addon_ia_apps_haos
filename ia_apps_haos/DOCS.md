# IA Apps HAOS/HACS

<p align="center">
  <img src="https://raw.githubusercontent.com/DIAZGZA/ha_addon_ia_apps_haos/main/ia_apps_haos/logo.png" alt="IA Apps HAOS/HACS" width="320">
</p>

Chat de IA ejecutado **en local** mediante [Ollama](https://ollama.com), especializado en
crear y mantener **Apps de Home Assistant OS** y **repositorios HACS**. Incluye un system
prompt que actúa como arquitecto senior y que genera iconos, README/DOCS multilenguaje y
botones de instalación automática.

## Requisitos

- Un servidor **Ollama** accesible desde Home Assistant (otra App, un contenedor o una VM).
- Un modelo descargado en Ollama (recomendado para código: `qwen2.5-coder:7b`).

```bash
ollama pull qwen2.5-coder:7b
```

## Instalación

1. Añade el repositorio a Home Assistant (botón del README) o mediante
   **Ajustes → Complementos → Tienda → ⋮ → Repositorios**.
2. Instala **IA Apps HAOS/HACS**.
3. Configura las opciones (ver tabla) y arranca la App.
4. Abre el panel lateral **IA Apps**.

## Opciones

| Opción | Tipo | Por defecto | Descripción |
|---|---|---|---|
| `server_url` | str | *(vacío)* | Si se rellena (p. ej. `http://IP_VM:8099`), la App **delega** el chat en un servidor IA Apps en una VM y HAOS no se satura. Si está vacío, habla directamente con Ollama. |
| `ollama_url` | url | `http://homeassistant.local:11434` | URL del servidor Ollama (se usa si `server_url` está vacío). |
| `model` | str | `qwen2.5-coder:7b` | Modelo a usar (debe estar descargado en Ollama). |
| `temperature` | float | `0.3` | Creatividad de las respuestas (0 = determinista). |
| `num_ctx` | int | `8192` | Tamaño de la ventana de contexto. |
| `system_prompt` | str | *(vacío)* | Si se rellena, **sustituye** al prompt integrado. |
| `system_prompt_extra` | str | *(vacío)* | Texto que se **añade** al final del prompt (sin publicarlo). Úsalo para tus instrucciones privadas (p. ej. tus pautas de generación de repos). |
| `system_prompt_file` | str | *(vacío)* | **Ruta a un archivo** con el prompt base (p. ej. `/config/ia_apps/prompt.md` o `/share/ia_prompt.md`). Si se rellena, tiene prioridad sobre `system_prompt`. Ver [Prompt desde un archivo](#prompt-desde-un-archivo). |
| `system_prompt_extra_file` | str | *(vacío)* | **Ruta a un archivo** con el prompt extra/modificado que se añade al final. Prioridad sobre `system_prompt_extra`. |
| `github_token` | password | *(vacío)* | **Token de GitHub** (oculto) para que el agente **cree repos y add-ons**. Ver [Token de GitHub](#token-de-github-crear-repos-y-add-ons). |
| `anthropic_api_key` | password | *(vacío)* | **API key de Anthropic** (oculta), opcional, para que el agente escale a Claude en código complejo. Déjala vacía si no la usas. |
| `web_search` | bool | `false` | Activa la **búsqueda web**. Con ella puesta, al escribir `/web <pregunta>` el agente busca en internet (DuckDuckGo, sin API key), lee los primeros resultados y responde citando las fuentes. |
| `web_results` | int | `3` | Número de resultados web a leer por búsqueda. |
| `server_token` | str | *(vacío)* | Token que la App **envía** al servidor de la VM (si ese servidor exige token). Modo cliente. |
| `auth_token` | str | *(vacío)* | Token que **exige** esta instancia en `/api/chat`. Úsalo solo si expones el servidor (modo VM). En la App local no hace falta: ya está detrás del acceso de Home Assistant. |

## Token de GitHub (crear repos y add-ons)

Para que el agente pueda **crear repositorios y add-ons** en tu cuenta de GitHub (en una rama
`pruebas` y, cuando confirmes, fusionarlos a `main`), necesita un token con permiso de escritura.

**1. Solicitar el token en GitHub:**

1. Entra en **[github.com/settings/tokens](https://github.com/settings/tokens)** → *Generate new
   token* → **«Generate new token (classic)»**.
2. Ponle un nombre (p. ej. `agente-ia-apps`) y una caducidad (90 días es razonable).
3. Marca **únicamente** el scope **`repo`** (no marques `delete_repo`).
4. Pulsa *Generate token* y **copia** el valor `ghp_...` (solo se muestra una vez).

**2. Integrarlo en el add-on:**

1. Abre **Ajustes → Complementos → IA Apps HAOS/HACS → Configuración**.
2. Pega el token en el campo **`github_token`** (es un campo oculto tipo contraseña).
3. Guarda y **reinicia** el add-on.

El add-on envía el token a su servidor (la VM) solo por la red interna y **nunca lo publica ni lo
registra**. Si un día quieres revocarlo, hazlo en GitHub y pega otro: el anterior deja de valer.

> Opcional: el campo **`anthropic_api_key`** permite que, en código complejo, el agente escale a
> Claude. La API de Anthropic es de **pago por uso** (no viene con Claude Pro). Déjalo vacío si no
> lo necesitas.

## Prompt desde un archivo

Puedes mantener el system prompt en un **archivo** en lugar de pegarlo en la configuración (más
cómodo para prompts largos y para editarlos con el editor de archivos o por Samba):

1. Crea el archivo, por ejemplo `/config/ia_apps/prompt.md` (o en `/share/`), con el texto del
   prompt. El add-on tiene acceso de **solo lectura** a `/config` y `/share`.
2. En **Configuración**, pon esa ruta en **`system_prompt_file`**.
3. Para instrucciones privadas que se **añaden** al final (tus pautas de generación de repos), usa
   un segundo archivo y ponlo en **`system_prompt_extra_file`**.
4. Guarda y **reinicia** el add-on.

Prioridad: el **archivo** manda sobre el texto de `system_prompt` / `system_prompt_extra`. Si
delegas en una VM (`server_url`), el add-on **lee el archivo y envía el prompt** a la VM, que es la
que lo aplica.

## Búsqueda web (RAG)

El modelo local **no navega** por sí solo. Si activas `web_search`, puedes pedirle que
busque escribiendo en el chat:

```
/web config.yaml ingress home assistant add-on
```

El agente busca en DuckDuckGo, descarga el texto de los primeros `web_results` resultados,
se lo pasa al modelo y responde **citando las fuentes** al final. Si delegas en una VM
(`server_url`), la búsqueda la hace el servidor de la VM (actívala allí con `WEB_SEARCH=true`).

## Uso como servidor en una VM

El mismo backend se puede desplegar fuera de Home Assistant (p. ej. en una VM de Proxmox)
para que la IA no consuma recursos de Home Assistant. En ese caso, rellena la opción
`server_url` con la dirección del servidor de la VM (`http://IP_VM:8099`). El despliegue del
servidor en la VM (Docker Compose, script automático de Proxmox y manual) se gestiona en un
**repositorio aparte**.

## Solución de problemas

- **«No se puede contactar con Ollama»**: revisa `ollama_url` y que el servicio Ollama esté
  arrancado y accesible desde la red de Home Assistant.
- **Respuestas vacías o error de modelo**: confirma que el `model` está descargado
  (`ollama list`).

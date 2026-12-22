# IA Apps HAOS/HACS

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
| `web_search` | bool | `false` | Activa la **búsqueda web**. Con ella puesta, al escribir `/web <pregunta>` el agente busca en internet (DuckDuckGo, sin API key), lee los primeros resultados y responde citando las fuentes. |
| `web_results` | int | `3` | Número de resultados web a leer por búsqueda. |
| `server_token` | str | *(vacío)* | Token que la App **envía** al servidor de la VM (si ese servidor exige token). Modo cliente. |
| `auth_token` | str | *(vacío)* | Token que **exige** esta instancia en `/api/chat`. Úsalo solo si expones el servidor (modo VM). En la App local no hace falta: ya está detrás del acceso de Home Assistant. |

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

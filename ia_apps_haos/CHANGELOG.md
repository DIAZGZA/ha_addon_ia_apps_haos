# Changelog

## 0.7.0 - 2026-12-31

### Añadido
- **Registro de depuración en la propia app** (botón «🐞 Registro»): panel que muestra
  los eventos del backend para depurar errores — cada petición de chat, la ruta elegida
  (local Ollama o VM, inyección de estado en vivo), la llamada a Ollama/VM con su estado
  y tiempo, y los **errores con detalle** (código HTTP, motivo, traza). Botón ↻ Refrescar
  y casilla «auto» (refresco cada 2 s).
- Endpoint `GET …/debug` con el modo activo (local/VM), `server_url`/`ollama_url`,
  modelo, si hay Supervisor y búsqueda web, y los últimos 250 eventos.

## 0.6.0 - 2026-12-31

### Añadido
- **Acceso en vivo al Supervisor en lenguaje natural**: al preguntar en el chat (sin
  escribir un comando) por revisar el sistema / qué add-ons hay / su estado / errores /
  logs, el add-on inyecta automáticamente el estado real (estado + apps + errores) para
  que el modelo responda con datos de verdad en vez de decir que no tiene acceso.

### Cambiado
- El prompt deja claro que el asistente **sí tiene acceso** a este Home Assistant
  (`hassio_api` + `hassio_role: manager`) y no debe negarlo ni remitir a la web/SSH.

## 0.5.0 - 2026-12-24

### Añadido
- **Configuración**: `github_token` y `anthropic_api_key` (campos **ocultos** tipo contraseña).
  El add-on los **reenvía a la VM** para que el agente cree repos/add-ons o escale a Claude;
  nunca se publican ni se registran.
- **Configuración**: `system_prompt_file` y `system_prompt_extra_file` — ruta a un **archivo**
  (en `/config` o `/share`) con el prompt base y el prompt extra/modificado. Tienen prioridad
  sobre el texto. El add-on lee el archivo y envía el prompt a la VM.
- Acceso de **solo lectura** a `/config` y `/share` (`map`) para poder leer esos archivos.
- La **versión del add-on** se muestra ahora en la cabecera y el pie del panel.

## 0.4.0 - 2026-12-24

### Añadido — Fase 3: ver, diagnosticar y reparar add-ons instalados
- Acceso al **Supervisor** (`hassio_api: true` + `hassio_role: manager`), solo desde el add-on.
- **`/apps`** (`/addons`): lista los add-ons instalados con su estado y versión.
- **`/estado`**: salud de Home Assistant (Core, Supervisor, nº de add-ons en marcha).
- **`/logs <slug>`**: últimas líneas del log de un add-on.
- **`/errores`**: add-ons en error o parados.
- **`/repara <slug>`**: recoge la info y el **log** del add-on y los pasa al modelo para que
  diagnostique la causa raíz y proponga el arreglo (puede sugerir `/web` para buscar la solución).
- Estos comandos se ejecutan en el add-on (tiene el `SUPERVISOR_TOKEN`), no se delegan a la VM.

## 0.3.0 - 2026-12-22

### Añadido
- **Token de acceso** para exponer el servidor con seguridad:
  - `auth_token`: la instancia **exige** ese token en `/api/chat` (modo servidor/VM).
  - `server_token`: la App **envía** ese token al servidor de la VM (modo cliente).
- La interfaz web pide el token y lo recuerda si el servidor responde 401.

## 0.2.0 - 2026-12-22

### Añadido
- **Búsqueda web (RAG)**: con la opción `web_search` activada, al escribir `/web <pregunta>`
  en el chat el agente busca en internet (DuckDuckGo, sin API key), lee los primeros
  resultados y responde **citando las fuentes**.
- Nuevas opciones `web_search` (bool) y `web_results` (int).

## 0.1.1 - 2026-12-21

### Añadido
- Opción **`system_prompt_extra`**: texto que se añade al prompt (sin publicarlo), para tus
  instrucciones privadas.

### Cambiado
- El system prompt del repo público contiene **solo la persona** (arquitecto HAOS/HACS). Las
  pautas privadas de generación de repos se añaden con `system_prompt_extra`.
- El despliegue en VM (Docker, script de Proxmox y manual PDF) se traslada a un repositorio
  aparte.

## 0.1.0 - 2026-12-21

### Añadido
- Primera versión de **IA Apps HAOS/HACS**.
- Chat web (panel **ingress**) conectado a un servidor **Ollama local** (`/api/chat`).
- System prompt integrado: arquitecto de **Apps de HAOS** y **repositorios HACS**, con las
  pautas de generación de repos (iconos, README/DOCS multilenguaje y botones de instalación).
- Opciones: `ollama_url`, `model`, `temperature`, `num_ctx` y `system_prompt` (override).
- Mismo backend desplegable como **servidor en una VM** (carpeta `server/`, Docker/standalone).

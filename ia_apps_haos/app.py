#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IA Apps HAOS/HACS — chat web (ingress o standalone) sobre Ollama local.

Sirve una interfaz de chat y reenvía la conversación a un servidor Ollama
(`/api/chat`) anteponiendo el system prompt (arquitecto HAOS/HACS + pautas de
generación de repos). Funciona igual como App de Home Assistant (ingress) o como
servidor en una VM (Docker/standalone). Configuración por variables de entorno.

Solo librería estándar.
"""
import collections
import html as _html
import json
import logging
import os
import re as _re
import sys
import time as _time
import traceback as _tb
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOG = logging.getLogger("ia_apps")

# --- Registro avanzado en memoria para depurar desde la propia app (panel 🐞) ---
RINGLOG = collections.deque(maxlen=400)


def dbg(level, msg, **extra):
    """Apunta un evento del backend (y al log del add-on). level: info|warn|error."""
    entry = {"t": _time.strftime("%H:%M:%S"), "lvl": level, "msg": str(msg)}
    if extra:
        try:
            entry["x"] = {k: (str(v)[:400]) for k, v in extra.items()}
        except Exception:  # noqa: BLE001
            pass
    RINGLOG.append(entry)
    (LOG.error if level == "error" else LOG.warning if level == "warn" else LOG.info)(
        "%s %s", msg, entry.get("x", ""))

APP_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_PORT = int(os.environ.get("WEB_PORT", "8099"))
# Si SERVER_URL está definido, esta instancia delega el trabajo (prompt + Ollama) en
# otro servidor IA Apps (p. ej. una VM de Proxmox) para no saturar Home Assistant.
SERVER_URL = (os.environ.get("SERVER_URL") or "").strip().rstrip("/")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://homeassistant.local:11434").rstrip("/")
MODEL = os.environ.get("MODEL", "qwen2.5-coder:7b")
try:
    TEMPERATURE = float(os.environ.get("TEMPERATURE", "0.3") or 0.3)
except ValueError:
    TEMPERATURE = 0.3
try:
    NUM_CTX = int(os.environ.get("NUM_CTX", "8192") or 8192)
except ValueError:
    NUM_CTX = 8192
# Búsqueda web (RAG): con /web <pregunta>, busca en internet y pasa el texto al modelo.
WEB_SEARCH = (os.environ.get("WEB_SEARCH", "") or "").lower() in ("1", "true", "yes", "on")
try:
    WEB_RESULTS = int(os.environ.get("WEB_RESULTS", "3") or 3)
except ValueError:
    WEB_RESULTS = 3
try:
    WEB_FETCH_CHARS = int(os.environ.get("WEB_FETCH_CHARS", "2500") or 2500)
except ValueError:
    WEB_FETCH_CHARS = 2500
_UA = "Mozilla/5.0 (compatible; IA-Apps/1.0; +local)"
# Token de acceso. AUTH_TOKEN: si está, ESTE servidor lo exige en /api/chat.
# SERVER_TOKEN: si está (y hay SERVER_URL), se envía al servidor remoto.
AUTH_TOKEN = (os.environ.get("AUTH_TOKEN") or "").strip()
SERVER_TOKEN = (os.environ.get("SERVER_TOKEN") or "").strip()
# Versión del add-on (la pone run.sh con bashio::addon.version); se muestra en el panel.
VERSION = (os.environ.get("ADDON_VERSION") or "").strip()
# Credenciales que el usuario pone EN LA CONFIGURACIÓN del add-on (campos ocultos). Se
# reenvían a la VM para que el agente cree repos (GitHub) o escale a Claude. Nunca se publican.
GITHUB_TOKEN_RW = (os.environ.get("GITHUB_TOKEN_RW") or "").strip()
ANTHROPIC_API_KEY = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
# Rutas a archivos (en /config o /share) con el prompt base y el prompt extra/modificado.
SYSTEM_PROMPT_FILE = (os.environ.get("SYSTEM_PROMPT_FILE") or "").strip()
SYSTEM_PROMPT_EXTRA_FILE = (os.environ.get("SYSTEM_PROMPT_EXTRA_FILE") or "").strip()


def _auth_headers() -> dict:
    return {"Authorization": "Bearer " + SERVER_TOKEN} if SERVER_TOKEN else {}


def _http_get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept-Language": "es,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        cs = r.headers.get_content_charset() or "utf-8"
        return r.read().decode(cs, "replace")


def web_search(query, n):
    """Busca en DuckDuckGo (lite, sin API key) y devuelve [{title,url}]."""
    doc = _http_get("https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(query))
    out = []
    for m in _re.finditer(r'<a[^>]+class="result-link"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', doc, _re.S):
        url = _html.unescape(m.group(1))
        title = _html.unescape(_re.sub(r"<[^>]+>", "", m.group(2))).strip()
        if url.startswith("http"):
            out.append({"url": url, "title": title or url})
        if len(out) >= n:
            break
    return out


def _strip_html(doc):
    doc = _re.sub(r"(?is)<(script|style|nav|header|footer|svg|noscript).*?</\1>", " ", doc)
    doc = _re.sub(r"(?s)<[^>]+>", " ", doc)
    return _re.sub(r"\s+", " ", _html.unescape(doc)).strip()


def web_context(query):
    """Devuelve (bloque_de_contexto, fuentes) para inyectar al modelo."""
    try:
        res = web_search(query, WEB_RESULTS)
    except Exception as e:  # noqa: BLE001
        return None, f"(la búsqueda web falló: {e})"
    if not res:
        return None, "(sin resultados web)"
    blocks, cites = [], []
    for i, r in enumerate(res, 1):
        try:
            txt = _strip_html(_http_get(r["url"]))[:WEB_FETCH_CHARS]
        except Exception:  # noqa: BLE001
            txt = "(no se pudo leer la página)"
        blocks.append(f"[{i}] {r['title']} — {r['url']}\n{txt}")
        cites.append(f"[{i}] {r['url']}")
    ctx = ("Resultados de búsqueda web (hoy). Úsalos para responder con datos actuales y "
           "cita las fuentes por su número:\n\n" + "\n\n".join(blocks))
    return ctx, "\n".join(cites)


def _read_prompt_file(path: str) -> str:
    """Lee un archivo de prompt (p. ej. en /config o /share). Vacío si no se puede."""
    if not path:
        return ""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read().strip()
    except Exception as e:  # noqa: BLE001
        LOG.warning("No se pudo leer el archivo de prompt '%s': %s", path, e)
        return ""


def _resolved_prompt() -> str:
    """Prompt base: tiene prioridad el archivo (system_prompt_file); si no, el texto."""
    return _read_prompt_file(SYSTEM_PROMPT_FILE) or (os.environ.get("SYSTEM_PROMPT") or "").strip()


def _resolved_prompt_extra() -> str:
    """Prompt extra/modificado: prioridad el archivo; si no, el texto."""
    return _read_prompt_file(SYSTEM_PROMPT_EXTRA_FILE) or (os.environ.get("SYSTEM_PROMPT_EXTRA") or "").strip()


def system_prompt() -> str:
    override = _resolved_prompt()
    if override:
        base = override
    else:
        try:
            with open(os.path.join(APP_DIR, "system_prompt.md"), "r", encoding="utf-8") as fh:
                base = fh.read().strip()
        except Exception:  # noqa: BLE001
            base = "Eres un asistente experto en Home Assistant OS (Apps) y HACS. Responde en español."
    # Instrucciones privadas añadidas por el usuario en SU instancia (no van en el repo).
    extra = _resolved_prompt_extra()
    if extra:
        base = base + "\n\n" + extra
    return base


def ollama_chat(messages: list) -> dict:
    """Llama a Ollama /api/chat (stream=false). Devuelve {'reply':...} o {'error':...}."""
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": system_prompt()}] + messages,
        "stream": False,
        "options": {"temperature": TEMPERATURE, "num_ctx": NUM_CTX},
    }
    req = urllib.request.Request(
        OLLAMA_URL + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json"})
    t0 = _time.time()
    dbg("info", "Ollama → /api/chat", url=OLLAMA_URL, model=MODEL, msgs=len(payload["messages"]))
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.loads(r.read() or b"{}")
        reply = (data.get("message") or {}).get("content", "")
        dbg("info", "Ollama OK", ms=int((_time.time() - t0) * 1000), chars=len(reply))
        return {"reply": reply}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        msg = body
        try:
            msg = json.loads(body).get("error", body)
        except Exception:  # noqa: BLE001
            pass
        dbg("error", f"Ollama HTTP {e.code}", detalle=msg, ms=int((_time.time() - t0) * 1000))
        return {"error": f"Ollama HTTP {e.code}: {msg}"}
    except urllib.error.URLError as e:
        dbg("error", "Ollama inaccesible", url=OLLAMA_URL, reason=str(e.reason))
        return {"error": f"No se puede contactar con Ollama en {OLLAMA_URL}: {e.reason}"}
    except Exception as e:  # noqa: BLE001
        dbg("error", "Ollama error inesperado", detalle=repr(e), tb=_tb.format_exc()[-400:])
        return {"error": f"Error inesperado: {e}"}


def remote_chat(messages: list) -> dict:
    """Delega el chat en otro servidor IA Apps (SERVER_URL). El prompt lo aplica el
    servidor remoto; aquí le reenviamos, si el usuario los configuró, el prompt (de
    archivo u opción), el prompt extra y las credenciales (GitHub / Anthropic) para que
    la VM pueda crear repos o escalar a Claude. Nada de esto se publica ni se registra."""
    payload = {"messages": messages}
    sp = _resolved_prompt()
    spx = _resolved_prompt_extra()
    if sp:
        payload["system_prompt"] = sp
    if spx:
        payload["system_prompt_extra"] = spx
    if GITHUB_TOKEN_RW:
        payload["github_token_rw"] = GITHUB_TOKEN_RW
    if ANTHROPIC_API_KEY:
        payload["anthropic_key"] = ANTHROPIC_API_KEY
    req = urllib.request.Request(
        SERVER_URL + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", **_auth_headers()})
    t0 = _time.time()
    dbg("info", "VM → /api/chat", url=SERVER_URL, msgs=len(messages),
        prompt_reenviado=bool(sp), extra_reenviado=bool(spx))
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            out = json.loads(r.read() or b"{}")
        if "error" in out:
            dbg("error", "VM devolvió error", detalle=out.get("error"), ms=int((_time.time() - t0) * 1000))
        else:
            dbg("info", "VM OK", ms=int((_time.time() - t0) * 1000),
                chars=len((out.get("reply") or "")))
        return out
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        dbg("error", f"VM HTTP {e.code}", detalle=body, ms=int((_time.time() - t0) * 1000))
        return {"error": f"Servidor VM HTTP {e.code}: {body}"}
    except urllib.error.URLError as e:
        dbg("error", "VM inaccesible", url=SERVER_URL, reason=str(e.reason))
        return {"error": f"No se puede contactar con el servidor VM en {SERVER_URL}: {e.reason}"}
    except Exception as e:  # noqa: BLE001
        dbg("error", "VM error inesperado", detalle=repr(e), tb=_tb.format_exc()[-400:])
        return {"error": f"Error inesperado: {e}"}


def ollama_models() -> dict:
    if SERVER_URL:
        req = urllib.request.Request(SERVER_URL + "/health", method="GET", headers=_auth_headers())
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read() or b"{}")
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": f"servidor VM: {e}"}
    req = urllib.request.Request(OLLAMA_URL + "/api/tags", method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read() or b"{}")
        return {"ok": True, "models": [m.get("name") for m in data.get("models", [])]}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "error": str(e)}


def _index_html() -> str:
    return (INDEX_HTML.replace("__MODEL__", MODEL).replace("__OLLAMA__", OLLAMA_URL)
            .replace("__VERSION__", VERSION or "—"))


# ---------------------------------------------------------------------------
# FASE 3 — acceso al Supervisor de Home Assistant (solo dentro del add-on, que
# tiene SUPERVISOR_TOKEN con hassio_api:true + hassio_role:manager). Permite VER
# las apps instaladas, su estado y sus logs, y DIAGNOSTICAR/REPARAR sus problemas.
# Estos comandos se ejecutan AQUÍ (no se delegan a la VM).
# ---------------------------------------------------------------------------
SUPERVISOR_TOKEN = (os.environ.get("SUPERVISOR_TOKEN") or "").strip()
SUPERVISOR_API = "http://supervisor"
_SV_ONLY = ("Este comando solo funciona desde el add-on de Home Assistant "
            "(necesita acceso al Supervisor). Dale al add-on `hassio_api: true` + "
            "`hassio_role: manager` y reinstálalo.")
HAOS_REF_SHORT = (
    "Recordatorio HAOS: un add-on se define en config.yaml (slug, version, arch, ports, ingress, "
    "options/schema, hassio_api, privilegios mínimos); Dockerfile parte de ghcr.io/hassio-addons/base; "
    "run.sh usa s6-overlay y bashio. Fallos típicos: version no incrementada, options/schema que no cuadran, "
    "puerto de ingress != puerto real, falta hassio_api, permisos en /data, CRLF en run.sh, dependencia/imagen "
    "base inexistente.")


def _sv_req(method, path, body=None):
    if not SUPERVISOR_TOKEN:
        return None, _SV_ONLY
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        SUPERVISOR_API + path, data=data, method=method,
        headers={"Authorization": "Bearer " + SUPERVISOR_TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        return None, "Supervisor HTTP %s: %s" % (e.code, e.read().decode("utf-8", "replace")[:200])
    except Exception as e:  # noqa: BLE001
        return None, "No se pudo contactar con el Supervisor: %s" % e
    try:
        return json.loads(raw or b"{}"), None
    except Exception:  # noqa: BLE001
        return {"_raw": raw.decode("utf-8", "replace")}, None


def _sv_addons():
    d, err = _sv_req("GET", "/addons")
    if err:
        return None, err
    return (((d or {}).get("data") or {}).get("addons") or []), None


def _valid_slug(s):
    s = (s or "").strip()
    return s and all(c in "abcdefghijklmnopqrstuvwxyz0123456789_-" for c in s)


def sv_list():
    addons, err = _sv_addons()
    if err:
        return err
    if not addons:
        return "No hay add-ons instalados (o sin acceso)."
    ico = {"started": "🟢", "stopped": "⚪", "error": "🔴", "unknown": "❔"}
    rows = sorted(addons, key=lambda a: (a.get("name") or "").lower())
    lines = ["**Add-ons instalados (%d):**" % len(rows)]
    for a in rows:
        st = a.get("state", "unknown")
        upd = " ⬆️" if a.get("update_available") else ""
        lines.append("- %s **%s** `%s` v%s%s"
                     % (ico.get(st, "•"), a.get("name", "?"), a.get("slug", "?"), a.get("version", "?"), upd))
    lines.append("\n`/logs <slug>` · `/errores` · `/repara <slug>` (diagnostica con sus logs).")
    return "\n".join(lines)


def sv_errores():
    addons, err = _sv_addons()
    if err:
        return err
    err_a = [a for a in addons if a.get("state") == "error"]
    stop_a = [a for a in addons if a.get("state") == "stopped"]
    if not err_a and not stop_a:
        return "✅ Ningún add-on en error; todos los instalados están en marcha."
    out = []
    if err_a:
        out.append("🔴 **En error:** " + ", ".join("`%s`" % a.get("slug") for a in err_a))
    if stop_a:
        out.append("⚪ **Parados:** " + ", ".join("`%s`" % a.get("slug") for a in stop_a)
                   + " (puede ser normal si son bajo demanda)")
    out.append("\nDiagnostica uno con `/repara <slug>` o mira `/logs <slug>`.")
    return "\n".join(out)


def sv_estado():
    sup, _e1 = _sv_req("GET", "/supervisor/info")
    if sup is None:
        return _e1 or _SV_ONLY
    core, _e2 = _sv_req("GET", "/core/info")
    addons, _e3 = _sv_addons()
    sd = (sup or {}).get("data") or {}
    cd = (core or {}).get("data") or {}
    n = len(addons or [])
    run = len([a for a in (addons or []) if a.get("state") == "started"])
    healthy = cd.get("healthy", True)
    return ("**Estado de Home Assistant**\n"
            "- Core: %s %s\n- Supervisor: %s\n- Add-ons: %d instalados, %d en marcha\n\n"
            "`/apps` lista todos · `/errores` los que fallan."
            % (cd.get("version", "?"), "✅" if healthy else "⚠️ no healthy",
               sd.get("version", "?"), n, run))


def sv_logs(slug):
    if not _valid_slug(slug):
        return "Uso: `/logs <slug>` (mira `/apps` para el slug exacto)."
    d, err = _sv_req("GET", "/addons/%s/logs" % slug)
    if err:
        return "No pude leer el log de `%s`: %s" % (slug, err)
    txt = (d or {}).get("_raw", "") if isinstance(d, dict) else ""
    txt = (txt or "").strip() or "(log vacío)"
    lines = txt.splitlines()[-40:]
    return "**Log de `%s`** (últimas %d líneas):\n```\n%s\n```" % (slug, len(lines), "\n".join(lines))


# ¿la pregunta en lenguaje natural pide inspeccionar/diagnosticar ESTE Home Assistant?
_SV_VERBO = _re.compile(r"(?i)\b(revisa|revisar|rev[ií]sa|comprueba|chequea|mira|muestra|mu[eé]strame|lista|dame|ver|diagnostica|diagn[oó]stic\w*|estado|status|salud|health|errores?|fallos?|logs?|registros?)\b")
_SV_NOMBRE = _re.compile(r"(?i)\b(haos|supervisor|home\s*assistant|\bhass?io\b|add-?ons?|\bapps?\b|aplicaciones|sistema|instalad\w*)\b")


def _wants_overview(t):
    return bool(SUPERVISOR_TOKEN) and bool(_SV_VERBO.search(t)) and bool(_SV_NOMBRE.search(t))


def sv_overview():
    """Resumen en vivo (estado + apps + errores) para inyectar al modelo cuando el
    usuario pide revisar el sistema en lenguaje natural (sin escribir un comando)."""
    parts = [sv_estado(), sv_list(), sv_errores()]
    return ("DATOS EN VIVO DE ESTE HOME ASSISTANT (obtenidos ahora del Supervisor). "
            "Úsalos como verdad para responder; NO digas que no tienes acceso ni remitas "
            "al usuario a la interfaz web o SSH:\n\n" + "\n\n".join(p for p in parts if p))


def sv_repara_context(slug):
    if not _valid_slug(slug):
        return None, "Uso: `/repara <slug>` (mira `/apps`). Diagnostico el add-on con sus logs."
    info, err = _sv_req("GET", "/addons/%s/info" % slug)
    if err:
        return None, "No pude leer el add-on `%s`: %s" % (slug, err)
    logs, _e = _sv_req("GET", "/addons/%s/logs" % slug)
    log_txt = (logs or {}).get("_raw", "") if isinstance(logs, dict) else ""
    d = (info or {}).get("data") or {}
    meta = "%s v%s · estado %s · repo %s" % (
        d.get("name", slug), d.get("version", "?"), d.get("state", "?"), d.get("url", "?"))
    inject = [
        {"role": "system", "content": HAOS_REF_SHORT},
        {"role": "system", "content": "ADD-ON INSTALADO: %s\n\nÚLTIMO LOG:\n%s"
                                       % (meta, (log_txt[-3500:] or "(sin log)"))},
        {"role": "user", "content": ("Diagnostica por qué falla este add-on instalado: di la causa raíz en "
                                     "una frase y el arreglo concreto, archivo por archivo, listo para pegar. "
                                     "Si necesitas datos recientes de una librería o de Home Assistant, dímelo "
                                     "para buscarlo en internet (/web).")}]
    return inject, None


class Handler(BaseHTTPRequestHandler):
    server_version = "IAApps/0.1"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        if LOG.isEnabledFor(logging.DEBUG):
            LOG.debug("web: " + fmt, *args)

    def _send(self, body, status=200, ctype="text/html; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _path(self):
        return self.path.split("?", 1)[0].rstrip("/") or "/"

    def do_GET(self):
        p = self._path()
        if p == "/" or p.endswith("/index.html"):
            self._send(_index_html())
        elif p.endswith("/health"):
            self._send(json.dumps(ollama_models()), ctype="application/json")
        elif p.endswith("/debug"):
            info = {
                "modo": ("VM" if SERVER_URL else "local (Ollama)"),
                "server_url": SERVER_URL or None,
                "ollama_url": OLLAMA_URL,
                "model": MODEL,
                "supervisor": bool(SUPERVISOR_TOKEN),
                "web_search": bool(WEB_SEARCH),
                "eventos": list(RINGLOG)[-250:],
            }
            self._send(json.dumps(info, ensure_ascii=False), ctype="application/json")
        else:
            self._send(json.dumps({"error": "not found"}), status=404, ctype="application/json")

    def do_POST(self):
        p = self._path()
        if not p.endswith("/api/chat"):
            self._send(json.dumps({"error": "not found"}), status=404, ctype="application/json")
            return
        if AUTH_TOKEN:
            auth = self.headers.get("Authorization", "")
            tok = auth[7:].strip() if auth.lower().startswith("bearer ") else self.headers.get("X-Auth-Token", "").strip()
            if tok != AUTH_TOKEN:
                self._send(json.dumps({"error": "no autorizado"}), status=401, ctype="application/json")
                return
        length = int(self.headers.get("Content-Length", 0) or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception:  # noqa: BLE001
            self._send(json.dumps({"error": "JSON inválido"}), status=400, ctype="application/json")
            return
        messages = body.get("messages") or []
        if not isinstance(messages, list):
            messages = []
        sources = None
        last = messages[-1].get("content", "") if messages else ""
        dbg("info", "Chat recibido", modo=("VM" if SERVER_URL else "local"),
            mensajes=len(messages), ultimo=(last[:80] if isinstance(last, str) else ""))
        # --- FASE 3: comandos de Supervisor (se ejecutan AQUÍ, con SUPERVISOR_TOKEN) ---
        if isinstance(last, str) and last.strip().lower().startswith(
                ("/apps", "/addons", "/estado", "/logs", "/errores", "/repara")):
            cmd = last.strip()
            low = cmd.lower()
            arg = cmd.split(None, 1)[1].strip() if len(cmd.split(None, 1)) > 1 else ""

            def _reply_sv(txt):
                self._send(json.dumps({"reply": txt}, ensure_ascii=False),
                           status=200, ctype="application/json")

            if low.startswith(("/apps", "/addons")):
                _reply_sv(sv_list()); return
            if low.startswith("/estado"):
                _reply_sv(sv_estado()); return
            if low.startswith("/errores"):
                _reply_sv(sv_errores()); return
            if low.startswith("/logs"):
                _reply_sv(sv_logs(arg)); return
            if low.startswith("/repara"):
                aug, rerr = sv_repara_context(arg)
                if rerr:
                    _reply_sv(rerr); return
                messages = messages[:-1] + aug  # añade logs y cae al modelo (delegado o local)
        # --- acceso en vivo: si la pregunta (texto libre) pide revisar el sistema, inyecta el estado real ---
        elif isinstance(last, str) and not last.lstrip().startswith("/") and _wants_overview(last):
            messages = messages[:-1] + [
                {"role": "system", "content": sv_overview()},
                {"role": "user", "content": last}]
        if (not SERVER_URL and WEB_SEARCH and isinstance(last, str)
                and last.strip().lower().startswith(("/web ", "/buscar "))):
            query = last.split(" ", 1)[1].strip()
            ctx, sources = web_context(query)
            if ctx:
                messages = messages[:-1] + [
                    {"role": "system", "content": ctx},
                    {"role": "user", "content": query}]
            else:
                messages[-1]["content"] = query
        result = remote_chat(messages) if SERVER_URL else ollama_chat(messages)
        if sources and "reply" in result:
            result["reply"] += "\n\nFuentes:\n" + sources
        status = 200 if "reply" in result else 502
        self._send(json.dumps(result, ensure_ascii=False), status=status, ctype="application/json")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        datefmt="%H:%M:%S", stream=sys.stdout)
    if SERVER_URL:
        LOG.info("IA Apps HAOS/HACS — delegando en servidor VM %s (HAOS solo hace de interfaz)", SERVER_URL)
    else:
        LOG.info("IA Apps HAOS/HACS — modelo '%s' vía Ollama %s", MODEL, OLLAMA_URL)
    LOG.info("Búsqueda web (/web): %s", "ACTIVADA" if WEB_SEARCH else "desactivada (WEB_SEARCH=true para activar)")
    if AUTH_TOKEN:
        LOG.info("Token de acceso (AUTH_TOKEN): EXIGIDO en /api/chat")
    if SERVER_TOKEN:
        LOG.info("Se enviará SERVER_TOKEN al servidor remoto")
    chk = ollama_models()
    if chk.get("ok"):
        if not SERVER_URL:
            LOG.info("Ollama OK. Modelos: %s", ", ".join(chk.get("models") or []) or "(ninguno)")
        else:
            LOG.info("Servidor VM accesible.")
    else:
        LOG.warning("Backend no accesible todavía (%s). Revisa 'server_url'/'ollama_url'.", chk.get("error"))
    try:
        httpd = ThreadingHTTPServer(("0.0.0.0", WEB_PORT), Handler)
    except OSError as exc:
        LOG.error("No se pudo abrir el puerto %d: %s", WEB_PORT, exc)
        return 1
    LOG.info("IA Apps escuchando en el puerto %d.", WEB_PORT)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


INDEX_HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>IA Apps HAOS/HACS</title>
<style>
:root{--bg:#0d1117;--bg2:#161b22;--line:#273040;--txt:#e6edf3;--mut:#8b98a9;--acc:#58b4dc;--user:#1f6feb;}
*{box-sizing:border-box;} html,body{height:100%;}
body{margin:0;background:var(--bg);color:var(--txt);font-family:-apple-system,Segoe UI,Roboto,Arial,sans-serif;display:flex;flex-direction:column;}
header{padding:10px 14px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:10px;}
header b{font-size:15px;} header small{color:var(--mut);}
#chat{flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:12px;max-width:900px;width:100%;margin:0 auto;}
.msg{padding:10px 14px;border-radius:12px;white-space:pre-wrap;line-height:1.45;max-width:92%;}
.user{align-self:flex-end;background:var(--user);color:#fff;border-bottom-right-radius:3px;}
.bot{align-self:flex-start;background:var(--bg2);border:1px solid var(--line);border-bottom-left-radius:3px;}
.bot pre{background:#0b0f14;border:1px solid var(--line);border-radius:8px;padding:10px;overflow-x:auto;}
.role{font-size:11px;color:var(--mut);margin:0 0 4px;}
footer{border-top:1px solid var(--line);padding:10px;max-width:900px;width:100%;margin:0 auto;display:flex;gap:8px;}
textarea{flex:1;resize:none;height:52px;background:var(--bg2);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:10px;font-family:inherit;font-size:14px;}
button{background:var(--acc);color:#04121a;border:0;border-radius:10px;padding:0 18px;font-weight:700;cursor:pointer;}
button:disabled{opacity:.5;cursor:default;}
.foot{color:var(--mut);font-size:11px;text-align:center;padding:4px;}
.ghost{background:transparent;border:1px solid var(--line);color:var(--txt);padding:4px 10px;font-size:12px;font-weight:600;border-radius:8px;cursor:pointer;}
#dbg{position:fixed;inset:0;background:rgba(0,0,0,.55);display:none;z-index:9;}
#dbg.open{display:flex;}
#dbgbox{margin:auto;background:var(--bg2);border:1px solid var(--line);border-radius:12px;width:min(840px,94vw);max-height:85vh;display:flex;flex-direction:column;}
#dbghd{display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid var(--line);}
#dbghd b{font-size:14px;} #dbghd .sp{flex:1;}
#dbgmeta{padding:8px 12px;color:var(--mut);font-size:12px;border-bottom:1px solid var(--line);}
#dbglog{overflow:auto;padding:8px 12px;font-family:ui-monospace,Consolas,monospace;font-size:12px;line-height:1.5;}
.ev{white-space:pre-wrap;border-bottom:1px solid #1b2230;padding:3px 0;}
.ev .tt{color:var(--mut);} .ev.error{color:#ff7b72;} .ev.warn{color:#e3b341;} .ev .xx{color:var(--mut);}
</style></head>
<body>
<header><b>🤖 IA Apps HAOS/HACS</b><small>v__VERSION__ · Ollama · __MODEL__</small><span style="flex:1"></span><button id="dbgbtn" class="ghost">🐞 Registro</button></header>
<div id="chat"></div>
<footer>
  <textarea id="inp" placeholder="Escribe tu pregunta… (Enter envía, Shift+Enter salto de línea)"></textarea>
  <button id="send">Enviar</button>
</footer>
<div class="foot">IA Apps HAOS/HACS v__VERSION__ · DIAZGZA · for Home Assistant</div>
<div id="dbg"><div id="dbgbox">
  <div id="dbghd"><b>🐞 Registro de depuración</b><span class="sp"></span>
    <button id="dbgref" class="ghost">↻ Refrescar</button>
    <label class="ghost" style="display:flex;gap:4px;align-items:center;"><input type="checkbox" id="dbgauto"> auto</label>
    <button id="dbgx" class="ghost">✕</button></div>
  <div id="dbgmeta"></div>
  <div id="dbglog"></div>
</div></div>
<script>
const chat=document.getElementById('chat'), inp=document.getElementById('inp'), send=document.getElementById('send');
const history=[];
function esc(s){return s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
function fmt(t){ // ```code``` -> <pre>, resto escapado
  let out='',i=0,parts=t.split('```');
  for(let k=0;k<parts.length;k++){ out += (k%2===1) ? '<pre>'+esc(parts[k].replace(/^[a-zA-Z0-9_-]*\n/,''))+'</pre>' : esc(parts[k]); }
  return out;
}
function add(role,text){const d=document.createElement('div');d.className='msg '+(role==='user'?'user':'bot');
  d.innerHTML='<div class="role">'+(role==='user'?'Tú':'IA')+'</div>'+(role==='user'?esc(text):fmt(text));
  chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d;}
async function ask(){
  const q=inp.value.trim(); if(!q) return;
  inp.value=''; add('user',q); history.push({role:'user',content:q});
  send.disabled=true; const th=add('bot','… pensando');
  try{
    const h={'Content-Type':'application/json'}; const tk=localStorage.getItem('ia_token'); if(tk) h['Authorization']='Bearer '+tk;
    let r=await fetch('api/chat',{method:'POST',headers:h,body:JSON.stringify({messages:history})});
    if(r.status===401){ const t=prompt('Este agente pide un token de acceso:'); if(t){ localStorage.setItem('ia_token',t); h['Authorization']='Bearer '+t;
      r=await fetch('api/chat',{method:'POST',headers:h,body:JSON.stringify({messages:history})}); } }
    const j=await r.json();
    if(j.reply){ th.innerHTML='<div class="role">IA</div>'+fmt(j.reply); history.push({role:'assistant',content:j.reply}); }
    else { th.innerHTML='<div class="role">IA</div>⚠️ '+esc(j.error||'Error'); }
  }catch(e){ th.innerHTML='<div class="role">IA</div>⚠️ '+esc(''+e); }
  chat.scrollTop=chat.scrollHeight; send.disabled=false; inp.focus();
}
send.onclick=ask;
inp.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();ask();}});
add('bot','¡Listo! Soy tu arquitecto de Apps de HAOS y repositorios HACS. ¿En qué trabajamos hoy: una **App de HAOS**, un **repositorio HACS** o la **reparación** de uno existente?\n\n💡 Para buscar en internet escribe: /web tu pregunta');
// --- panel de registro de depuración ---
const dbg=document.getElementById('dbg'),dbgbtn=document.getElementById('dbgbtn'),dbglog=document.getElementById('dbglog'),dbgmeta=document.getElementById('dbgmeta'),dbgauto=document.getElementById('dbgauto');
let dbgTimer=null;
async function loadDbg(){
  try{
    const r=await fetch('debug'); const j=await r.json();
    dbgmeta.textContent='modo: '+j.modo+'  ·  model: '+j.model+'  ·  supervisor: '+(j.supervisor?'sí':'no')+'  ·  web: '+(j.web_search?'sí':'no')+(j.server_url?('  ·  VM: '+j.server_url):('  ·  ollama: '+j.ollama_url));
    dbglog.innerHTML=(j.eventos||[]).map(function(e){
      const x=e.x?('  '+Object.keys(e.x).map(k=>k+'='+e.x[k]).join('  ')):'';
      return '<div class="ev '+esc(e.lvl||'')+'"><span class="tt">'+esc(e.t||'')+'</span> '+esc(e.msg||'')+'<span class="xx">'+esc(x)+'</span></div>';
    }).join('')||'<div class="ev">sin eventos todavía</div>';
    dbglog.scrollTop=dbglog.scrollHeight;
  }catch(e){ dbglog.textContent='Error cargando /debug: '+e; }
}
dbgbtn.onclick=function(){dbg.classList.add('open');loadDbg();};
document.getElementById('dbgx').onclick=function(){dbg.classList.remove('open');if(dbgTimer){clearInterval(dbgTimer);dbgTimer=null;}dbgauto.checked=false;};
document.getElementById('dbgref').onclick=loadDbg;
dbgauto.onchange=function(){ if(dbgauto.checked){dbgTimer=setInterval(loadDbg,2000);} else if(dbgTimer){clearInterval(dbgTimer);dbgTimer=null;} };
</script>
</body></html>"""


if __name__ == "__main__":
    raise SystemExit(main())

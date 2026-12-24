#!/usr/bin/with-contenv bashio
# ==============================================================================
# IA Apps HAOS/HACS — arranque de la App (lee opciones y lanza el servidor)
# ==============================================================================
set -e

export SERVER_URL="$(bashio::config 'server_url')"
export OLLAMA_URL="$(bashio::config 'ollama_url')"
export MODEL="$(bashio::config 'model')"
export TEMPERATURE="$(bashio::config 'temperature')"
export NUM_CTX="$(bashio::config 'num_ctx')"
export SYSTEM_PROMPT="$(bashio::config 'system_prompt')"
export SYSTEM_PROMPT_EXTRA="$(bashio::config 'system_prompt_extra')"
export SYSTEM_PROMPT_FILE="$(bashio::config 'system_prompt_file')"
export SYSTEM_PROMPT_EXTRA_FILE="$(bashio::config 'system_prompt_extra_file')"
export GITHUB_TOKEN_RW="$(bashio::config 'github_token')"
export ANTHROPIC_API_KEY="$(bashio::config 'anthropic_api_key')"
export ADDON_VERSION="$(bashio::addon.version 2>/dev/null || echo '')"
export WEB_PORT=8099
export WEB_SEARCH="$(bashio::config 'web_search')"
export WEB_RESULTS="$(bashio::config 'web_results')"
export SERVER_TOKEN="$(bashio::config 'server_token')"
export AUTH_TOKEN="$(bashio::config 'auth_token')"

if bashio::var.has_value "${SERVER_URL}"; then
  bashio::log.info "Iniciando IA Apps HAOS/HACS (delegando en servidor VM: ${SERVER_URL})..."
else
  bashio::log.info "Iniciando IA Apps HAOS/HACS (modelo: ${MODEL}, Ollama: ${OLLAMA_URL})..."
fi

exec python3 /app.py

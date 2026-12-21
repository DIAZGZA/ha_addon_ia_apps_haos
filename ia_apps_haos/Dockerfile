ARG BUILD_FROM
FROM ${BUILD_FROM}

ENV LANG=C.UTF-8

RUN apk add --no-cache python3

COPY app.py system_prompt.md run.sh /
RUN chmod a+x /run.sh

LABEL \
  io.hass.name="IA Apps HAOS/HACS" \
  io.hass.description="Chat de IA (Ollama local) para crear y mantener Apps de HAOS y repos HACS" \
  io.hass.type="addon" \
  maintainer="DIAZGZA"

CMD [ "/run.sh" ]

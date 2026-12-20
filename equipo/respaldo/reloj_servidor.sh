#!/usr/bin/env bash
# Lanza el workflow «Reloj» (reloj.yml) de GitHub Actions desde fuera de GitHub. RESPALDO del cron programado de GitHub (que a veces llega con horas
# de retraso o se pausa). Preparado el 11/12/2026 y DESACTIVADO: no hace nada hasta que el dueño instala el temporizador (ver LEEME.md).
#
# Uso:   reloj_servidor.sh [--dry-run]
#   --dry-run  comprueba el fichero del token y enseña qué haría, SIN llamar a GitHub.
# Token: /etc/neogest/reloj.env (solo root; una línea GH_TOKEN=...). Se puede cambiar la ruta con NEOGEST_RELOJ_ENV. El token NUNCA se imprime
#        y no va en la línea de comandos (curl lo lee de la entrada estándar), así que no sale en `ps` ni en el registro.
# Repo y rama: Deisputnik/neogestlab-redes, main (NEOGEST_REPO / NEOGEST_REF para cambiarlos).
# Salida: 0 = disparado (HTTP 204) o --dry-run correcto; 1 = fallo (el motivo sale en el registro).
set -u
ENV_FILE="${NEOGEST_RELOJ_ENV:-/etc/neogest/reloj.env}"
REPO="${NEOGEST_REPO:-Deisputnik/neogestlab-redes}"
REF="${NEOGEST_REF:-main}"
WORKFLOW="reloj.yml"
URL="https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

log() { printf '%s reloj_servidor: %s\n' "$(date '+%F %T')" "$*"; }

if [ ! -r "$ENV_FILE" ]; then
  log "ERROR: no puedo leer $ENV_FILE (créalo con instalar_reloj_servidor.sh y pega ahí el token)"; exit 1
fi
perm=$(stat -c '%a' "$ENV_FILE" 2>/dev/null || echo "?")
case "$perm" in
  600|400) ;;
  *) log "AVISO: $ENV_FILE tiene permisos $perm; debería ser 600 (chmod 600 $ENV_FILE)" ;;
esac
# se lee la línea del token sin ejecutar el fichero (por si trae caracteres raros)
TOKEN=$(grep -E '^(GH_TOKEN|GITHUB_TOKEN)=' "$ENV_FILE" | head -n 1 | cut -d= -f2- | tr -d '"'"'"' \r')
if [ -z "$TOKEN" ] || [ "$TOKEN" = "PEGA_AQUI_EL_TOKEN" ]; then
  log "ERROR: falta el token en $ENV_FILE (línea GH_TOKEN=...)"; exit 1
fi

if [ "$DRY" = 1 ]; then
  log "--dry-run: haría POST ${URL} con {\"ref\":\"${REF}\"} usando el token de $ENV_FILE (${#TOKEN} caracteres; no se muestra)"
  if command -v gh >/dev/null 2>&1; then log "--dry-run: usaría la herramienta gh"; else log "--dry-run: usaría curl"; fi
  log "--dry-run: no se ha llamado a GitHub"; exit 0
fi

if command -v gh >/dev/null 2>&1; then
  if GH_TOKEN="$TOKEN" gh api -X POST "repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches" -f "ref=${REF}" >/dev/null 2>&1; then
    log "OK: Reloj lanzado con gh (${REPO}@${REF})"; exit 0
  fi
  log "gh no pudo lanzarlo; pruebo con curl"
fi
if ! command -v curl >/dev/null 2>&1; then log "ERROR: no hay ni gh ni curl"; exit 1; fi
codigo=$(printf 'header = "Authorization: Bearer %s"\n' "$TOKEN" | curl -sS --max-time 30 -K - -o /dev/null -w '%{http_code}' -X POST \
  -H 'Accept: application/vnd.github+json' -H 'X-GitHub-Api-Version: 2022-11-28' -H 'User-Agent: neogest-reloj-servidor' \
  -H 'Content-Type: application/json' -d "{\"ref\":\"${REF}\"}" "$URL" 2>/dev/null || echo "000")
if [ "$codigo" = "204" ]; then log "OK: Reloj lanzado con curl (${REPO}@${REF})"; exit 0; fi
case "$codigo" in
  401) log "ERROR 401: el token no vale o ha caducado (renovarlo: LEEME.md, sección «Renovar el token del reloj»)" ;;
  403|404) log "ERROR $codigo: el token no tiene permiso «Actions: Read and write» sobre ${REPO}, o el repo/workflow no existe" ;;
  422) log "ERROR 422: GitHub rechaza la rama «${REF}» o el workflow no admite lanzamiento manual" ;;
  000) log "ERROR: sin conexión con GitHub" ;;
  *) log "ERROR: GitHub respondió HTTP $codigo" ;;
esac
exit 1

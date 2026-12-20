#!/usr/bin/env bash
# Instala (o actualiza) el Reloj de respaldo en el servidor de casa (Ubuntu Server con systemd). IDEMPOTENTE: se puede ejecutar cuantas veces haga falta.
# Uso:   sudo bash instalar_reloj_servidor.sh              instala; activa el temporizador SOLO si ya hay un token pegado en /etc/neogest/reloj.env
#        sudo bash instalar_reloj_servidor.sh --desinstalar   para el temporizador y quita los ficheros (deja /etc/neogest/reloj.env)
# Preparado el 11/12/2026, DESACTIVADO por defecto: hasta que alguien lo ejecute y pegue el token, no pasa nada.
set -eu
AQUI="$(cd "$(dirname "$0")" && pwd)"
BIN="${NEOGEST_BIN:-/usr/local/bin/neogest-reloj-servidor}"   # las tres rutas se pueden cambiar solo para probar
UNIDADES="${NEOGEST_UNIDADES:-/etc/systemd/system}"
ENVDIR="${NEOGEST_ENVDIR:-/etc/neogest}"
ENVFILE=$ENVDIR/reloj.env
export NEOGEST_RELOJ_ENV=$ENVFILE

if [ "$(id -u)" != 0 ]; then echo "Ejecútalo con sudo:  sudo bash $0 $*"; exit 1; fi
command -v systemctl >/dev/null 2>&1 || { echo "Este servidor no usa systemd: usa la vía 2 (cron-job.org) del LEEME.md"; exit 1; }

if [ "${1:-}" = "--desinstalar" ]; then
  systemctl disable --now neogest-reloj.timer 2>/dev/null || true
  rm -f "$UNIDADES/neogest-reloj.service" "$UNIDADES/neogest-reloj.timer" "$BIN"
  systemctl daemon-reload
  echo "Reloj de respaldo desinstalado (el token de $ENVFILE se ha dejado; bórralo tú si ya no lo quieres)."
  exit 0
fi

install -m 0755 "$AQUI/reloj_servidor.sh" "$BIN"
for u in neogest-reloj.service neogest-reloj.timer; do
  if ! cmp -s "$AQUI/$u" "$UNIDADES/$u" 2>/dev/null; then install -m 0644 "$AQUI/$u" "$UNIDADES/$u"; echo "Instalado $u"; fi
done
install -d -m 0750 "$ENVDIR"
if [ ! -f "$ENVFILE" ]; then
  umask 077
  printf '# Token de GitHub (de grano fino, solo el repo neogestlab-redes, permiso Actions: lectura y escritura). Una sola línea, sin comillas.\nGH_TOKEN=PEGA_AQUI_EL_TOKEN\n' > "$ENVFILE"
  echo "Creado $ENVFILE (vacío): pega el token en la línea GH_TOKEN="
fi
chmod 600 "$ENVFILE"; chown root:root "$ENVFILE"
systemctl daemon-reload

if grep -Eq '^(GH_TOKEN|GITHUB_TOKEN)=.+' "$ENVFILE" && ! grep -q 'PEGA_AQUI_EL_TOKEN' "$ENVFILE"; then
  if "$BIN" --dry-run; then
    systemctl enable --now neogest-reloj.timer
    echo "Temporizador ACTIVADO. Próximos disparos:"; systemctl list-timers neogest-reloj.timer --no-pager | head -n 3
  fi
else
  systemctl disable --now neogest-reloj.timer 2>/dev/null || true
  echo "Todo instalado pero el temporizador sigue DESACTIVADO: falta el token."
  echo "Pega el token con:  sudo nano $ENVFILE   y vuelve a ejecutar:  sudo bash $0"
fi

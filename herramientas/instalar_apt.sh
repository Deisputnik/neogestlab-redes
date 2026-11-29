#!/usr/bin/env bash
# Instala paquetes apt usando los .deb cacheados en /tmp/apt-debs (actions/cache, clave por ImageVersion del runner). Sin caché o si algo falla,
# hace lo de siempre (apt-get update + install). 29/11/2026: ahorra ~10 s por job (el update + la descarga de ~40 paquetes).
# Uso: bash herramientas/instalar_apt.sh ffmpeg fonts-montserrat ...
set +e
PAQ="$*"
comprobar() { for p in $PAQ; do dpkg -s "$p" >/dev/null 2>&1 || return 1; done; return 0; }
D=/tmp/apt-debs
if ls "$D"/*.deb >/dev/null 2>&1; then
  sudo dpkg -i "$D"/*.deb >/dev/null 2>&1
  if comprobar; then echo "apt: instalado desde la caché de .deb"; exit 0; fi
  echo "apt: la caché no sirvió; instalación normal"
fi
sudo apt-get update -qq
mkdir -p "$D"; sudo rm -f "$D"/*.deb
# se bajan (con dependencias que falten) a la caché y luego se instalan; si la descarga falla, instalación directa
if sudo apt-get install -y -qq --download-only -o Dir::Cache::archives="$D" $PAQ >/dev/null 2>&1; then
  sudo chmod -R a+r "$D"; sudo rm -f "$D"/lock; sudo rm -rf "$D"/partial
fi
sudo apt-get install -y -qq $PAQ >/dev/null
comprobar || { echo "::error::no se pudieron instalar: $PAQ"; exit 1; }

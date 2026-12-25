#!/usr/bin/env bash
# Instala paquetes apt usando los .deb cacheados en /tmp/apt-debs (actions/cache, clave por ImageVersion del runner). Sin caché o si algo falla,
# hace lo de siempre (apt-get update + install). 29/11/2026: ahorra ~10 s por job (el update + la descarga de ~40 paquetes).
# 25/12/2026: cada intento tiene tope de tiempo y, si falla o se cuelga, se repite sin el espejo de Azure (uno colgado dejó parados los vídeos de Rosendo 55 min).
# Uso: bash herramientas/instalar_apt.sh ffmpeg fonts-montserrat ...
set +e
PAQ="$*"
comprobar() { for p in $PAQ; do dpkg -s "$p" >/dev/null 2>&1 || return 1; done; return 0; }
apt_() { sudo timeout -k 10 "$1" apt-get -o Acquire::Retries=3 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 -o DPkg::Lock::Timeout=60 "${@:2}"; }
comprobar && { echo "apt: ya estaba todo"; exit 0; }
D=/tmp/apt-debs
if ls "$D"/*.deb >/dev/null 2>&1; then
  sudo dpkg -i "$D"/*.deb >/dev/null 2>&1
  if comprobar; then echo "apt: instalado desde la caché de .deb"; exit 0; fi
  echo "apt: la caché no sirvió; instalación normal"
fi
mkdir -p "$D"
for i in 1 2 3 4; do
  if [ "$i" -gt 1 ]; then
    echo "::warning::apt: intento $((i-1)) fallido o colgado; se repite por otro servidor"
    sudo sed -i '/azure\.archive/d' /etc/apt/apt-mirrors.txt 2>/dev/null
    sudo sed -i 's#azure\.archive\.ubuntu\.com#archive.ubuntu.com#g' /etc/apt/sources.list /etc/apt/sources.list.d/*.sources 2>/dev/null
    sudo dpkg --configure -a >/dev/null 2>&1; sleep 5
  fi
  apt_ 120 update -qq
  sudo rm -f "$D"/*.deb
  # se bajan (con dependencias que falten) a la caché y luego se instalan; si la descarga falla, instalación directa
  if apt_ 300 install -y -qq --download-only -o Dir::Cache::archives="$D" $PAQ >/dev/null 2>&1; then
    sudo chmod -R a+r "$D"; sudo rm -f "$D"/lock; sudo rm -rf "$D"/partial
  fi
  apt_ 300 install -y -qq $PAQ >/dev/null
  comprobar && exit 0
done
echo "::error::no se pudieron instalar: $PAQ"; exit 1

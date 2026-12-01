#!/usr/bin/env python3
"""PANEL DEL CONTROLADOR (29/11/2026). Genera docs/index.html (un solo archivo, sin JS externo) desde equipo/control/estado.json.

Uso: python3 herramientas/panel.py [ruta_estado.json]
Sin datos sensibles: solo piezas, tipos, roles, horas y acciones automáticas.
"""
import html
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTADO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, "equipo", "control", "estado.json")
SALIDA = os.path.join(RAIZ, "docs", "index.html")
COLOR = {"VERDE": "#2ecc71", "ÁMBAR": "#f0a500", "ROJO": "#e74c3c"}


def e(x):
    return html.escape("" if x is None else str(x))


def cargar(p):
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def filas(items, cols):
    if not items:
        return f'<tr><td colspan="{len(cols)}" class="vacio">(ninguna)</td></tr>'
    return "".join("<tr>" + "".join(f"<td>{e(i.get(c))}</td>" for c in cols) + "</tr>" for i in items)


def capacidad_voz_html(cv):
    """Líneas del bloque «capacidad de voz» (las mismas que ESTADO.md; voz_capacidad.lineas_md)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import voz_capacidad
        return "".join(f"<li>{e(l[2:] if l.startswith('- ') else l)}</li>" for l in voz_capacidad.lineas_md(cv))
    except Exception:
        return "<li>(sin datos)</li>"


def pagina(d):
    sem = d.get("semaforo") or "SIN DATOS"
    color = COLOR.get(sem, "#7f8c8d")
    res = d.get("reserva") or {}
    hist = (d.get("historial") or [])[-10:]
    hist_filas = "".join(
        f"<tr><td>{e(a.get('hora'))}</td><td>{e(a.get('regla'))}</td><td>{e(a.get('accion'))}</td>"
        f"<td>{e(', '.join(a.get('piezas') or []))}</td><td>{e(a.get('resultado'))}</td></tr>" for a in reversed(hist)
    ) or '<tr><td colspan="5" class="vacio">(sin acciones todavía)</td></tr>'
    tipos = "".join(f"<li>{e(t)}: {e(n)}</li>" for t, n in (d.get("piezas") or {}).get("por_tipo", {}).items()) or "<li>(ninguno)</li>"
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Neogest Lab · Centro de control</title>
<style>
  body {{ margin:0; background:#0f1115; color:#e8e8ea; font-family:Montserrat, system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif; }}
  main {{ max-width:960px; margin:0 auto; padding:24px 16px 48px; }}
  h1 {{ font-size:22px; margin:0 0 4px; }}
  h2 {{ font-size:16px; margin:28px 0 8px; color:#b8bcc6; }}
  .sem {{ display:flex; align-items:center; gap:14px; padding:18px; border-radius:12px; background:#181b22; }}
  .luz {{ width:44px; height:44px; border-radius:50%; background:{color}; box-shadow:0 0 18px {color}; }}
  .sub {{ color:#9aa0ad; font-size:13px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; background:#181b22; border-radius:10px; overflow:hidden; }}
  th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #262a33; vertical-align:top; }}
  th {{ color:#9aa0ad; font-weight:600; }}
  .vacio {{ color:#6b7079; font-style:italic; }}
  ul {{ margin:0; padding-left:18px; font-size:13px; }}
  .pie {{ margin-top:28px; color:#6b7079; font-size:12px; }}
</style>
</head>
<body>
<main>
  <h1>Centro de control · Neogest Lab</h1>
  <div class="sub">Última pasada: {e(d.get('hora_utc') or 'nunca')} · modo: {e(d.get('modo') or '-')}</div>

  <div class="sem" style="margin-top:16px">
    <div class="luz"></div>
    <div>
      <div style="font-size:18px;font-weight:700">{e(sem)}</div>
      <div class="sub">Reserva: {e(res.get('estado', '-'))} · aprobadas con vídeo: {e(res.get('aprobadas', '-'))} ·
      piezas paradas: {e((d.get('piezas') or {}).get('paradas', 0))} ·
      sin solución automática: {e((d.get('piezas') or {}).get('sin_solucion_auto', 0))}</div>
    </div>
  </div>

  <h2>Capacidad de voz de Gemini (hoy / mañana)</h2>
  <ul>{capacidad_voz_html(d.get('capacidad_voz'))}</ul>

  <h2>Reprogramadas (en vez de expirar)</h2>
  <table>
    <tr><th>Hora (UTC)</th><th>Pieza</th><th>De</th><th>A</th><th>Motivo</th></tr>
    {filas((d.get('reprogramadas') or [])[-6:], ['hora', 'pieza', 'de', 'a', 'motivo'])}
  </table>

  <h2>Piezas paradas</h2>
  <table>
    <tr><th>Pieza</th><th>Tipo</th><th>Rol</th><th>Urgencia</th><th>Sale (h)</th><th>Acción automática</th><th>Motivo</th></tr>
    {filas(d.get('atascos'), ['pieza', 'tipo', 'rol', 'urgencia', 'horas_para_salir', 'regla', 'motivo'])}
  </table>

  <h2>Piezas por tipo</h2>
  <ul>{tipos}</ul>

  <h2>Últimas 10 acciones</h2>
  <table>
    <tr><th>Hora (UTC)</th><th>Regla</th><th>Acción</th><th>Piezas</th><th>Resultado</th></tr>
    {hist_filas}
  </table>

  <h2>Sin solución automática</h2>
  <table>
    <tr><th>Pieza</th><th>Parada (h)</th><th>Motivo</th></tr>
    {filas(d.get('sin_solucion_auto'), ['pieza', 'horas_parada', 'motivo'])}
  </table>

  <div class="pie">Estado detallado: equipo/control/ESTADO.md · Reglas: herramientas/controlador.py</div>
</main>
</body>
</html>
"""


def main():
    d = cargar(ESTADO)
    if not d:
        d = {"semaforo": "SIN DATOS", "hora_utc": "sin pasada todavía"}
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        f.write(pagina(d))
    print("panel escrito en", SALIDA)


if __name__ == "__main__":
    main()

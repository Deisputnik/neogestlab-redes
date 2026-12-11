#!/usr/bin/env python3
"""VERIFICACIÓN EXTREMO A EXTREMO del respaldo de Calidad (solo en la rama claude/prueba-respaldo-e2e; NO va a main).
Ejecuta el flujo REAL (`calidad_api.main`) con una ANTHROPIC_API_KEY inválida a propósito sobre COPIAS de 3 piezas en un directorio temporal:
  - llamada real a api.anthropic.com → 401 real del SDK → debe caer al respaldo de Gemini (llamadas reales, gratis);
  - 613 debe rechazarse por las reglas mecánicas sin llamar a Gemini (control_audio.json con «voz distinta del guion»);
  - 606 y 618 pasan por Gemini con el vídeo real (descarga, ffprobe, fotogramas).
Fase 2: sin ANTHROPIC_API_KEY (modo auto) sobre otra copia de 613 → respaldo directo.
Comprueba que NADA del repo cambia (hash de cola/, publicados/, revision/, descartados/, equipo/control, registro.log, tablon, pendiente_usuario).
No ejecuta guardar() (haría push a main): el stash se inspecciona."""
import hashlib, json, os, shutil, sys, tempfile, urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import calidad_api as ca
import calidad_gemini as R

PIDS = ["613_jambo_devolucion_vestido_etiqueta_boda", "606_jambo_comunidad_grupo_whatsapp_derrama", "618_jambo_plaza_garaje_trastero_clandestino"]
SALIDA = os.environ.get("E2E_SALIDA", "/tmp/e2e_respaldo")
VIGILADO = ["cola", "publicados", "revision", "descartados", "equipo/control", "registro.log", "equipo/tablon.md", "equipo/pendiente_usuario.md"]


def snapshot():
    h = hashlib.sha256()
    n = 0
    for rel in VIGILADO:
        ruta = os.path.join(RAIZ, rel)
        ficheros = [ruta] if os.path.isfile(ruta) else [os.path.join(d, f) for d, _, fs in os.walk(ruta) for f in fs]
        for f in sorted(ficheros):
            h.update(f.encode()); h.update(open(f, "rb").read()); n += 1
    return h.hexdigest(), n


def preparar(tmp, pids):
    cola = os.path.join(tmp, "cola")
    originales = {}
    for pid in pids:
        shutil.copytree(os.path.join(RAIZ, "cola", pid), os.path.join(cola, pid))
        c = os.path.join(cola, pid, "calidad.json")
        originales[pid] = {k: json.load(open(c)).get(k) for k in ("nota", "aprobado", "revisor")}
        os.remove(c)                       # copia sin calidad.json → pendiente de evaluar
        pj = os.path.join(cola, pid, "post.json")   # una pieza pendiente en producción lleva `video_externo`; estas ya lo consumieron (`_video_externo_usado`): se restaura SOLO en la copia
        post = json.load(open(pj))
        post["video_externo"] = post.get("video_externo") or post.get("_video_externo_usado")
        json.dump(post, open(pj, "w"), ensure_ascii=False)
    return cola, originales


def pasada(nombre, pids, env_clave):
    tmp = tempfile.mkdtemp(prefix="e2e_" + nombre + "_")
    cola, originales = preparar(tmp, pids)
    ca.COLA, ca.STASH, ca.TABLON = cola, os.path.join(tmp, "stash"), os.path.join(tmp, "tablon.md")
    llamadas = []
    orig = R._post_http

    def espia(modelo, clave, body):
        try:
            r = orig(modelo, clave, body)
            llamadas.append((modelo, 200))
            return r
        except urllib.error.HTTPError as e:
            llamadas.append((modelo, e.code))
            raise
    R._post_http = espia
    if env_clave is None:
        os.environ.pop("ANTHROPIC_API_KEY", None)
    else:
        os.environ["ANTHROPIC_API_KEY"] = env_clave
    sys.argv = ["calidad_api.py"]
    print(f"\n===== {nombre}: ANTHROPIC_API_KEY {'AUSENTE' if env_clave is None else 'INVÁLIDA a propósito'}; modo={R.leer_modo()} =====", flush=True)
    ca.main()
    R._post_http = orig
    res = {}
    for pid in pids:
        c = os.path.join(cola, pid, "calidad.json")
        d = json.load(open(c)) if os.path.exists(c) else None
        res[pid] = {"antes_anthropic": originales[pid], "ahora": None if d is None else {k: d.get(k) for k in ("nota", "aprobado", "revisor")},
                    "motivo1": (d or {}).get("motivos", [""])[0][:200] if d and d.get("motivos") else "", "respaldo": (d or {}).get("respaldo")}
    stash = ca.STASH
    reg = open(os.path.join(stash, "registro.txt")).read().strip() if os.path.exists(os.path.join(stash, "registro.txt")) else None
    pen = open(os.path.join(stash, "pendiente.txt")).read().strip() if os.path.exists(os.path.join(stash, "pendiente.txt")) else None
    return {"piezas": res, "llamadas_gemini": llamadas, "registro_log_linea": reg, "pendiente_usuario_linea": pen}


def main():
    antes = snapshot()
    assert R.leer_modo() == "auto", "el interruptor del repo debe estar en auto"
    out = {"fase1_clave_invalida": pasada("fase1", PIDS, "sk-ant-api03-INVALIDA-A-PROPOSITO-prueba-respaldo-0000000000000000"),
           "fase2_sin_clave": pasada("fase2", PIDS[:1], None)}
    despues = snapshot()
    out["repo_intacto"] = antes == despues
    out["ficheros_vigilados"] = antes[1]
    f1, f2 = out["fase1_clave_invalida"], out["fase2_sin_clave"]
    p = f1["piezas"]
    comprobaciones = {
        "repo_intacto (hash de cola/publicados/...)": out["repo_intacto"],
        "fase1: aviso en registro dice 401/AuthenticationError": bool(f1["registro_log_linea"]) and ("401" in f1["registro_log_linea"] or "Authentication" in f1["registro_log_linea"]),
        "fase1: 613 rechazada mecánicamente por el respaldo": p[PIDS[0]]["ahora"] is not None and p[PIDS[0]]["ahora"]["aprobado"] is False
            and p[PIDS[0]]["ahora"]["revisor"] == R.REVISOR and p[PIDS[0]]["motivo1"].startswith("MECÁNICO"),
        "fase1: 606 y 618 con veredicto o sin veredicto, nunca aprobadas por defecto": all(
            p[x]["ahora"] is None or p[x]["ahora"]["revisor"] == R.REVISOR for x in PIDS[1:]),
        "fase1: línea de pendiente_usuario": bool(f1["pendiente_usuario_linea"]),
        "fase2: 613 rechazada sin clave (respaldo directo)": f2["piezas"][PIDS[0]]["ahora"] is not None and f2["piezas"][PIDS[0]]["ahora"]["aprobado"] is False,
        "fase2: aviso menciona ANTHROPIC_API_KEY": bool(f2["registro_log_linea"]) and "ANTHROPIC_API_KEY" in f2["registro_log_linea"],
        "fase2: 0 llamadas a Gemini (rechazo mecánico)": len(f2["llamadas_gemini"]) == 0,
    }
    out["gemini_veredictos_reales"] = sum(1 for x in PIDS[1:] if p[x]["ahora"] is not None)   # informativo: depende de la cuota/503 de Gemini en ese momento
    out["comprobaciones"] = comprobaciones
    os.makedirs(SALIDA, exist_ok=True)
    json.dump(out, open(os.path.join(SALIDA, "e2e.json"), "w"), ensure_ascii=False, indent=2)
    print("\n" + json.dumps(out, ensure_ascii=False, indent=2))
    fallos = [k for k, v in comprobaciones.items() if not v]
    print("\nCOMPROBACIONES FALLIDAS:", fallos or "ninguna")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()

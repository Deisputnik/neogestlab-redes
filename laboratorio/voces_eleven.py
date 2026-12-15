"""Laboratorio de Vídeo · lista de voces de ElevenLabs para elegir la de cada personaje nuevo (montaje final).
Lee las voces que ven las cuentas de ElevenLabs del repo (claves en variables de entorno; NUNCA se imprimen ni se guardan) y escribe un JSON solo con datos públicos de cada voz:
id, nombre, categoría, etiquetas (género, acento, edad, uso), descripción y la url del audio de muestra (gratis, no gasta saldo).
Uso: voces_eleven.py <salida.json>. Sin ninguna clave utilizable escribe una lista vacía con el motivo."""
import datetime, json, os, sys, urllib.request

CLAVES = ("ELEVEN_KEY_A", "ELEVEN_KEY_B", "ELEVEN_KEY_C")


def pedir(clave, ruta):
    r = urllib.request.Request("https://api.elevenlabs.io" + ruta, headers={"xi-api-key": clave, "User-Agent": "neogest-laboratorio"})
    with urllib.request.urlopen(r, timeout=40) as f:
        return json.load(f)


def voces_de(clave):
    out, token = [], None
    for _ in range(12):   # v2 pagina; con 100 por página sobra
        ruta = "/v2/voices?page_size=100&include_total_count=false" + (f"&next_page_token={token}" if token else "")
        d = pedir(clave, ruta)
        out += d.get("voices") or []
        token = d.get("next_page_token")
        if not d.get("has_more") or not token:
            break
    return out


def main():
    salida = sys.argv[1]
    por_id, motivo = {}, []
    for i, nombre in enumerate(CLAVES):
        k = os.environ.get(nombre, "").strip()
        if not k:
            continue
        try:
            lista = voces_de(k)
        except Exception as e:  # noqa: BLE001  (el mensaje no lleva la clave)
            motivo.append(f"cuenta {i + 1}: {type(e).__name__}")
            continue
        for v in lista:
            vid = v.get("voice_id")
            if not vid:
                continue
            lab = v.get("labels") or {}
            x = por_id.setdefault(vid, {"id": vid, "nombre": str(v.get("name") or vid)[:80], "categoria": str(v.get("category") or "otras"),
                                        "genero": str(lab.get("gender") or ""), "acento": str(lab.get("accent") or ""), "edad": str(lab.get("age") or ""),
                                        "uso": str(lab.get("use_case") or lab.get("descriptive") or ""), "idioma": str(lab.get("language") or ""),
                                        "descripcion": str(v.get("description") or lab.get("description") or "")[:200],
                                        "muestra": str(v.get("preview_url") or ""), "cuentas": []})
            x["cuentas"].append(i + 1)
    voces = sorted(por_id.values(), key=lambda v: (v["categoria"], v["nombre"].lower()))
    json.dump({"voces": voces, "motivo": motivo, "n": len(voces), "generado": datetime.datetime.now(datetime.timezone.utc).isoformat()}, open(salida, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(voces)} voces" + (f" ({'; '.join(motivo)})" if motivo else ""))


main()

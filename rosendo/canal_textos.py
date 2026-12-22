"""Pone al día la descripción de los dos canales de YouTube de Rosendo. Solo cambia la frase del ritmo; el resto se conserva.
Uso: python3 rosendo/canal_textos.py [--simular]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publica
youtube = publica.youtube

CAMBIOS = {
    "es": ("Shorts nuevos los lunes, miércoles y viernes.", "Shorts nuevos todos los días."),
    "en": ("New Shorts Monday, Wednesday and Friday.", "New Shorts every day."),
}


def nueva(texto, idioma):
    viejo, nuevo = CAMBIOS[idioma]
    return texto.replace(viejo, nuevo)


def main(simular=False):
    fallos = 0
    for idioma in CAMBIOS:
        try:
            tok = publica.acceso(idioma)
            if not tok:
                raise RuntimeError("falta el permiso del canal")
            cab = {"Authorization": f"Bearer {tok}"}
            leer = f"{youtube.API}/channels?part=snippet,brandingSettings&mine=true"
            it = json.loads(youtube._peticion(leer, cabeceras=cab)[2])["items"][0]
            if it["snippet"].get("customUrl", "").lower() != json.load(open(publica.AGENDA, encoding='utf-8'))['canales'][idioma].lower():
                raise RuntimeError(f"el permiso es de otro canal: {it['snippet'].get('customUrl')}")
            canal = it["brandingSettings"]["channel"]
            antes = canal.get("description", "")
            despues = nueva(antes, idioma)
            if antes == despues:
                print(f"{idioma}: sin cambios. Ahora dice: {antes!r}")
                continue
            if not simular:
                canal["description"] = despues
                cuerpo = json.dumps({"id": it["id"], "brandingSettings": it["brandingSettings"]}).encode()
                youtube._peticion(f"{youtube.API}/channels?part=brandingSettings", cuerpo,
                                  {**cab, "Content-Type": "application/json"}, metodo="PUT")
                it = json.loads(youtube._peticion(leer, cabeceras=cab)[2])["items"][0]
            print(f"{idioma}: {it['brandingSettings']['channel'].get('description')!r}")
        except Exception as ex:
            fallos += 1
            print(f"::error::{idioma}: {ex}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main("--simular" in sys.argv))

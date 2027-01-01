"""Voz de un guion de Matías con ElevenLabs (orden del dueño: los créditos de Eleven son para voces).
Usa la clave con más saldo. Guarda matias/voces/<slug>.mp3 y .json (palabras con sus tiempos)."""
import base64, json, os, subprocess, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
API = "https://api.elevenlabs.io"
VOZ = "9ZO1spxvhrxOOrY16KSJ"   # la voz de Felipe en El Jambo (orden del dueño 02/01/2027: «utiliza a Felipe»)
MARGEN = 2000   # caracteres que nunca se gastan de una cuenta


def pide(ruta, clave, cuerpo=None):
    r = urllib.request.Request(API + ruta, data=json.dumps(cuerpo).encode() if cuerpo else None,
                               headers={"xi-api-key": clave, "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=180) as x:
        return json.loads(x.read())


def elige_clave(hacen_falta):
    mejor = None
    for n in ("ELEVENLABS_API_KEY_MATIAS", "ELEVENLABS_API_KEY", "ELEVENLABS_API_KEY_2", "ELEVENLABS_API_KEY_3"):
        c = os.environ.get(n, "").strip()
        if not c:
            continue
        try:
            s = pide("/v1/user/subscription", c)
        except Exception as ex:
            print(f"{n}: no sirve ({ex})")
            continue
        libre = s["character_limit"] - s["character_count"]
        print(f"{n}: plan {s.get('tier')}, {libre} libres")
        if libre - MARGEN >= hacen_falta and (not mejor or libre > mejor[0]):
            mejor = (libre, c)
    if not mejor:
        raise SystemExit("Ninguna clave de ElevenLabs con saldo")
    return mejor[1]


def elige_voz(clave):
    fija = os.environ.get("MATIAS_VOZ") or VOZ
    if fija:
        return fija
    voces = pide("/v1/voices", clave)["voices"]

    def nota(v):
        l = v.get("labels") or {}
        es = l.get("language") == "es" or any(i.get("language") == "es" for i in v.get("verified_languages") or [])
        return (v["name"].lower().startswith("johnny") is False, l.get("gender") == "male", es, l.get("age") == "young")
    v = max(voces, key=nota)
    print("voz:", v["name"], v["voice_id"])
    return v["voice_id"]


def palabras(al):
    """Agrupa las marcas por carácter en palabras {w,a,b}."""
    salida, w, a, b = [], "", 0, 0
    for c, i, f in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if w:
                salida.append({"w": w, "a": round(a, 3), "b": round(b, 3)})
            w = ""
            continue
        if not w:
            a = i
        w, b = w + c, f
    if w:
        salida.append({"w": w, "a": round(a, 3), "b": round(b, 3)})
    return salida


def main(slug):
    g = json.load(open(f"{D}/guiones/{slug}.json", encoding="utf-8"))
    texto = " ".join(g["frases"])
    clave = elige_clave(len(texto))
    r = pide(f"/v1/text-to-speech/{elige_voz(clave)}/with-timestamps?output_format=mp3_44100_128", clave,
             {"text": texto, "model_id": "eleven_multilingual_v2",
              "voice_settings": {"stability": 0.4, "similarity_boost": 0.8, "style": 0.4, "speed": 1.08}})
    os.makedirs(f"{D}/voces", exist_ok=True)
    open("/tmp/matias_voz.mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/matias_voz.mp3", "-af", "loudnorm=I=-15:TP=-1.5",
                    "-ar", "48000", "-b:a", "160k", f"{D}/voces/{slug}.mp3"], check=True)
    p = palabras(r["alignment"])
    json.dump({"segundos": p[-1]["b"], "palabras": p}, open(f"{D}/voces/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1])

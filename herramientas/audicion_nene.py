#!/usr/bin/env python3
"""Audición de la voz del Nene (orden del dueño 31/12/2026). Genera las 3 opciones de reparto_eleven.NENE_BASES con dos frases del capítulo 687
(una «con otros» y otra «con Rosa»), las anuncia como «opción 1, 2, 3» y mide cada una (duración, variación de tono y lo que entiende Whisper).
No publica nada. Uso: audicion_nene.py <salida>   (necesita ELEVENLABS_API_KEY y ELEVEN_VOZ_NUEVA)"""
import base64, json, os, subprocess, sys, urllib.error, urllib.request

HERR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERR)
import reparto_eleven as RE

FRASES = [("con_otros", {"h": "jambo", "v": "Por cinco euros, tu móvil dice que estás en la farmacia.", "emo": "chulea"}, False),
          ("con_rosa", {"h": "jambo", "v": "Y tú, aquí conmigo. Sublime.", "emo": "susurra"}, True)]


def api(ruta, clave, cuerpo=None):
    r = urllib.request.Request("https://api.elevenlabs.io" + ruta, data=json.dumps(cuerpo).encode() if cuerpo else None,
                               headers={"xi-api-key": clave, "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(r, timeout=180))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ElevenLabs HTTP {e.code}: {e.read()[:300]!r}")


def tono(mp3):
    """(duración en s, variación del tono en semitonos: más = más expresiva) por autocorrelación."""
    import numpy as np
    sr = 16000
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout, dtype=np.float32)
    f0 = []
    for i in range(0, len(x) - 640, 160):
        v = x[i:i + 640] - x[i:i + 640].mean()
        if np.sqrt((v * v).mean()) < 0.02:
            continue
        ac = np.correlate(v, v, "full")[639:]
        lo, hi = sr // 450, sr // 65
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45 * ac[0]:
            f0.append(sr / k)
    st = 12 * np.log2(np.array(f0) / np.median(f0)) if f0 else np.zeros(1)
    st = st[np.abs(st) < 12]   # fuera saltos de octava
    return round(len(x) / sr, 2), round(float(st.std()), 2)


def ffm(*a):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)


def main():
    salida = sys.argv[1]
    os.makedirs(salida, exist_ok=True)
    clave, voz = os.environ["ELEVENLABS_API_KEY"], os.environ.get("ELEVEN_VOZ_NUEVA")
    if not voz:
        sys.exit("la cuenta elegida no ve la voz nueva del Nene")
    print("Modelos de la cuenta:", [m.get("model_id") for m in api("/v1/models", clave)])
    informe, partes, gastado = [], [], 0
    nombres = {1: "uno", 2: "dos", 3: "tres"}
    for op in sorted(RE.NENE_BASES):
        aviso = os.path.join(salida, f"aviso{op}.mp3")
        subprocess.run(["edge-tts", "--voice", "es-ES-ElviraNeural", "--text", f"Opción {nombres[op]}.", "--write-media", aviso], check=True)
        partes.append(aviso)
        for nombre, escena, rosa in FRASES:
            v = RE.voz_nene(escena, RE.texto_tts("jambo", escena, set(), True), rosa, op)
            j = api(f"/v1/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_128", clave,
                    {"text": v["text"], "model_id": v["model"], "voice_settings": {"stability": v["stability"], "similarity_boost": 0.8, "style": v["style"], "use_speaker_boost": True, "speed": v["speed"]}})
            gastado += len(v["text"])
            f = os.path.join(salida, f"opcion{op}_{nombre}.mp3")
            open(f, "wb").write(base64.b64decode(j["audio_base64"]))
            partes.append(f)
            dur, st = tono(f)
            informe.append({"opcion": op, "frase": nombre, "guion": escena["v"], "enviado": v, "duracion": dur, "variacion_tono_st": st, "archivo": os.path.basename(f)})
    try:
        import control_audio as CA
        for x in informe:
            x["entendido"] = CA.texto_de(CA.transcribir(os.path.join(salida, x["archivo"])))
    except Exception as ex:
        print("sin transcripción:", ex)
    entradas, filtro = [], ""
    for i, p in enumerate(partes):
        entradas += ["-i", p]
        filtro += f"[{i}:a]loudnorm=I=-16:TP=-1.5,aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={1.0 if i % 3 == 2 else 0.5}[a{i}];"
    filtro += "".join(f"[a{i}]" for i in range(len(partes))) + f"concat=n={len(partes)}:v=0:a=1[o]"
    ffm(*entradas, "-filter_complex", filtro, "-map", "[o]", "-b:a", "160k", os.path.join(salida, "audicion_voz_nene.mp3"))
    json.dump({"caracteres_gastados": gastado, "muestras": informe}, open(os.path.join(salida, "audicion_voz_nene.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(informe, ensure_ascii=False, indent=1))
    subprocess.run(["node", os.path.join(HERR, "..", "render", "eleven_gasto.mjs"), "sumar", "audicion", str(gastado)], check=True)


if __name__ == "__main__":
    main()

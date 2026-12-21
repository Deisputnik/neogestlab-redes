"""Audición de voces gratuitas para Rosendo. No publica nada. Deja los mp3 en rosendo/voces/muestras/."""
import base64, json, os, struct, subprocess, time, urllib.error, urllib.request
API = "https://generativelanguage.googleapis.com/v1beta"
CLAVE = os.environ["GEMINI_API_KEY"]
D = "rosendo/voces/muestras"; os.makedirs(D, exist_ok=True)
PEDIDO = json.load(open("rosendo/voces/pedido.json", encoding="utf-8"))
inf = {}

def post(url, cuerpo):
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode(), method="POST",
                                 headers={"x-goog-api-key": CLAVE, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=240) as r:
        return json.loads(r.read())

def mp3(wav, nombre):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5", "-b:a", "128k", f"{D}/{nombre}.mp3"], check=True)

for v in PEDIDO["voces"]:
    n = v["nombre"]
    try:
        voz = v.get("voz")
        if v.get("disenar"):
            rv = post(f"{API}/voices", {"store": True, "voice": {"model": "gemini-3.8-flash-tts", "type": "prompted", "display_name": "Rosendo " + n,
                      "gender": "male", "language_code": "es-ES", "prompted": {"input": v["disenar"]}}})
            voz = rv.get("id")
        partes = [{"text": t, "speech_metadata": {"style": v["estilo"]}} for t in PEDIDO["frases"]]
        cuerpo = {"contents": [{"role": "user", "parts": partes}],
                  "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voz}}}}
        for intento, modelo in enumerate(["gemini-3.8-flash-tts", "gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]):
            try:
                resp = post(f"{API}/models/{modelo}:generateContent", cuerpo)
                pcm = b""
                for p in resp["candidates"][0]["content"]["parts"]:
                    d = (p.get("inlineData") or p.get("inline_data") or {}).get("data")
                    if d:
                        raw = base64.b64decode(d); pcm += raw[44:] if raw[:4] == b"RIFF" else raw
                wav = f"/tmp/{n}.wav"
                open(wav, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16) + b"data" + struct.pack("<I", len(pcm)) + pcm)
                inf[n] = {"voz": voz, "modelo": modelo, "segundos": round(len(pcm) / 48000, 1)}; mp3(wav, n)
                break
            except urllib.error.HTTPError as e:
                inf[n] = {"voz": voz, "error": e.read().decode("utf-8", "replace")[:300]}
                print(n, modelo, e.code, flush=True); time.sleep(65 if e.code == 429 else 10)
    except urllib.error.HTTPError as e:
        inf[n] = {"error": e.read().decode("utf-8", "replace")[:300]}
    except Exception as e:
        inf[n] = {"error": f"{type(e).__name__}: {e}"[:300]}
    print(n, inf[n], flush=True); time.sleep(22)

# referencia sin límite diario: edge-tts
try:
    texto = " ".join(PEDIDO["frases"])
    subprocess.run(["edge-tts", "--voice", "es-ES-AlvaroNeural", "--rate=+4%", "--pitch=-8Hz", "--text", texto, "--write-media", f"{D}/5_alvaro_edge.mp3"], check=True, timeout=120)
    inf["5_alvaro_edge"] = {"voz": "es-ES-AlvaroNeural"}
except Exception as e:
    inf["5_alvaro_edge"] = {"error": str(e)[:200]}
json.dump(inf, open(f"{D}/informe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

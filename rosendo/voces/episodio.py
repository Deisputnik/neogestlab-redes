"""Voz de un episodio de Rosendo: una sola petición TTS + marcas de tiempo por palabra. No publica nada."""
import base64, difflib, json, os, struct, subprocess, sys, time, urllib.error, urllib.request
API = "https://generativelanguage.googleapis.com/v1beta"
# Retención (orden del dueño, 21/12/2026): sin huecos entre frases y con entusiasmo.
RITMO = ("very high energy, enthusiastic and punchy like a hype storyteller, stresses the key words, "
         "fast pace, jumps straight into each sentence with no dramatic pauses")
HUECO = 0.22    # silencio máximo que se deja, en segundos
# Las claves altas primero, para no competir con las voces de Neogest Lab.
claves = [c for c in (os.environ.get(n) for n in [f"GEMINI_API_KEY_{i}" for i in range(10, 1, -1)] + ["GEMINI_API_KEY"]) if c]
D = "rosendo/voces/episodios"; os.makedirs(D, exist_ok=True)
from faster_whisper import WhisperModel
import numpy as np


def aprieta(pcm, hz=24000):
    """Recorta todo silencio largo (incluidos principio y final) para que no decaiga el ritmo."""
    x = np.frombuffer(pcm, np.int16)
    paso = hz // 100
    n = len(x) // paso
    rms = np.sqrt((x[:n * paso].astype(np.float32).reshape(n, paso) ** 2).mean(axis=1))
    mudo = rms < max(np.percentile(rms, 95) * 0.035, 120)
    quita = np.zeros(n, bool)
    i = 0
    while i < n:
        j = i
        while j < n and mudo[j] == mudo[i]:
            j += 1
        if mudo[i]:
            antes, despues = (0, 4) if i == 0 else (11, 0) if j == n else (11, 11)
            if i == 0 or j == n or j - i > int(HUECO * 100):
                quita[i + antes:max(j - despues, i + antes)] = True   # max: un hueco corto no da índices negativos
        i = j
    trozos = [x[k * paso:(k + 1) * paso] for k in range(n) if not quita[k]]
    return np.concatenate(trozos + [x[n * paso:]]).tobytes()


norm = lambda w: "".join(c for c in w.lower() if c.isalnum())
m = WhisperModel("small", device="cpu", compute_type="int8")
for slug in sys.argv[1:] or open("rosendo/voces/episodio.txt").read().split():
    g = json.load(open(f"rosendo/guiones/{slug}.json", encoding="utf-8"))
    estilo = g.get("estilo") or "Spanish storyteller from Spain, European Spanish accent, excited, funny, mischievous, talks straight to the listener"
    partes = [{"text": f, "speech_metadata": {"style": f"{estilo}, {RITMO}"}} for f in g["frases"]]
    cuerpo = {"contents": [{"role": "user", "parts": partes}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": g["voz"]}}}}
    pcm = b""
    for clave in claves:
        req = urllib.request.Request(f"{API}/models/gemini-3.8-flash-tts:generateContent", data=json.dumps(cuerpo).encode(), method="POST",
                                     headers={"x-goog-api-key": clave, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                resp = json.loads(r.read())
            for p in resp["candidates"][0]["content"]["parts"]:
                d = (p.get("inlineData") or p.get("inline_data") or {}).get("data")
                if d:
                    raw = base64.b64decode(d); pcm += raw[44:] if raw[:4] == b"RIFF" else raw
            break
        except urllib.error.HTTPError as e:
            print("clave", claves.index(clave), e.code, flush=True); time.sleep(65 if e.code == 429 else 5)
    assert pcm, "sin audio"
    antes = len(pcm) / 48000
    pcm = aprieta(pcm)
    print(f"{slug}: voz de {antes:.1f} s a {len(pcm) / 48000:.1f} s sin huecos", flush=True)
    open("/tmp/v.wav", "wb").write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16) + b"data" + struct.pack("<I", len(pcm)) + pcm)
    mp3 = f"{D}/{g['slug']}.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/v.wav", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "48000", "-b:a", "160k", mp3], check=True)
    pcm16 = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp3, "-f", "s16le", "-ar", "16000", "-ac", "1", "-"], capture_output=True, check=True).stdout
    segs, _ = m.transcribe(np.frombuffer(pcm16, np.int16).astype(np.float32) / 32768.0, language=g.get("idioma", "es"), word_timestamps=True)
    palabras = [{"w": w.word.strip(), "a": round(w.start, 3), "b": round(w.end, 3)} for s in segs for w in s.words]
    # La voz debe decir el guion: si el modelo se come frases, no se monta ni se sube.
    guion = [norm(w) for f in g["frases"] for w in f.split()]
    oido = [norm(p["w"]) for p in palabras]
    parecido = sum(b.size for b in difflib.SequenceMatcher(None, guion, oido, autojunk=False).get_matching_blocks()) / len(guion)
    if parecido < 0.75:
        os.remove(mp3)
        raise SystemExit(f"{slug}: la voz no coincide con el guion ({parecido:.0%})")
    print(f"{slug}: coincidencia con el guion {parecido:.0%}", flush=True)
    json.dump({"segundos": round(len(pcm) / 48000, 2), "palabras": palabras}, open(f"{D}/{g['slug']}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

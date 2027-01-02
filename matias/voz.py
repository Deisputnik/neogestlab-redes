"""Voz de un guion de Matías: la voz gratuita de Felipe en El Jambo (Gemini TTS; orden del dueño 02/01/2027: «la que usa Felipe, es gratis»).
Guarda matias/voces/<slug>.mp3 y .json (las palabras del guion con sus tiempos, medidos con Whisper)."""
import base64, difflib, json, os, struct, subprocess, sys, time, urllib.error, urllib.request
D = os.path.dirname(os.path.abspath(__file__))
VOZ = "voice_8cpbu1bdppu8"   # voz diseñada de Felipe (equipo/voz_gemini.json); solo existe en el proyecto de GEMINI_API_KEY
MODELOS = ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts")
ESTILO = ("streetwise and close, like a lively mate from the neighbourhood telling you a true story at the bar: casual, cheeky, huge intonation swings, "
          "act out the quoted lines, turns serious when money is at stake, fast pace, European Spanish from Spain, talks straight to the listener, no long pauses")
norm = lambda w: "".join(c for c in w.lower() if c.isalnum())


def alinea(frases, oidas):
    """Palabras del guion {w,a,b}: las que Whisper reconoce llevan su tiempo; las demás se reparten en el hueco."""
    guion = [w for f in frases for w in f.split()]
    sm = difflib.SequenceMatcher(None, [norm(w) for w in guion], [norm(o["w"]) for o in oidas], autojunk=False)
    t = [None] * len(guion)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            t[i + k] = (oidas[j + k]["a"], oidas[j + k]["b"])
    parecido = sum(x is not None for x in t) / len(guion)
    i = 0
    while i < len(guion):
        if t[i]:
            i += 1
            continue
        j = i
        while j < len(guion) and not t[j]:
            j += 1
        a = t[i - 1][1] if i else 0.0
        b = t[j][0] if j < len(guion) else oidas[-1]["b"]
        paso = max(b - a, 0.05 * (j - i)) / (j - i)
        for k in range(i, j):
            t[k] = (a + paso * (k - i), a + paso * (k - i + 1))
        i = j
    return [{"w": w, "a": round(a, 3), "b": round(b, 3)} for w, (a, b) in zip(guion, t)], parecido


def pide(frases):
    cuerpo = {"contents": [{"role": "user", "parts": [{"text": f, "speech_metadata": {"style": ESTILO}} for f in frases]}],
              "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": VOZ}}}}
    for modelo in MODELOS:
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent", data=json.dumps(cuerpo).encode(),
                                     method="POST", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                partes = json.loads(r.read())["candidates"][0]["content"]["parts"]
        except urllib.error.HTTPError as e:
            print(modelo, e.code, e.read()[:200], flush=True)
            time.sleep(5)
            continue
        pcm = b""
        for p in partes:
            d = (p.get("inlineData") or p.get("inline_data") or {}).get("data")
            if d:
                raw = base64.b64decode(d)
                pcm += raw[44:] if raw[:4] == b"RIFF" else raw
        if pcm:
            return pcm
    raise SystemExit("Sin voz de Felipe (cuota de Gemini agotada o clave sin la voz): se reintenta más tarde, nunca con otra voz")


def main(slug):
    import numpy as np
    from faster_whisper import WhisperModel
    g = json.load(open(f"{D}/guiones/{slug}.json", encoding="utf-8"))
    pcm = pide(g["frases"])
    os.makedirs(f"{D}/voces", exist_ok=True)
    open("/tmp/matias_voz.wav", "wb").write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16) + b"data" + struct.pack("<I", len(pcm)) + pcm)
    mp3 = f"{D}/voces/{slug}.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/matias_voz.wav", "-af", "atempo=1.12,loudnorm=I=-15:TP=-1.5", "-ar", "48000", "-b:a", "160k", mp3], check=True)
    pcm16 = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp3, "-f", "s16le", "-ar", "16000", "-ac", "1", "-"], capture_output=True, check=True).stdout
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(np.frombuffer(pcm16, np.int16).astype(np.float32) / 32768.0, language="es", word_timestamps=True)
    oidas = [{"w": w.word.strip(), "a": w.start, "b": w.end} for s in segs for w in s.words]
    palabras, parecido = alinea(g["frases"], oidas)
    if parecido < 0.75:
        os.remove(mp3)
        raise SystemExit(f"{slug}: la voz no coincide con el guion ({parecido:.0%})")
    print(f"{slug}: {len(pcm) / 48000:.1f} s, coincidencia {parecido:.0%}")
    json.dump({"segundos": palabras[-1]["b"], "palabras": palabras}, open(f"{D}/voces/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1])

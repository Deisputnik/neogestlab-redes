#!/usr/bin/env python3
"""Muestras de voz gratuita (Gemini TTS) para que el dueño elija la de Matías. Deja /tmp/muestras/<letra>_<nombre>.mp3. No publica nada."""
import base64, json, os, struct, subprocess, time, urllib.error, urllib.request
TEXTO = "¡Escucha! Si tu hijo te llama llorando y pide dinero, puede no ser él. Soy Matías, y te enseño a que no te la cuelen."
ESTILO = "Man from Spain, European Spanish accent from Spain, warm, energetic, clear, talks straight to the listener, no pauses"
PROPIA = os.environ.get("GEMINI_API_KEY", "")   # las voces diseñadas solo existen en el proyecto de esta clave
ALTAS = [os.environ.get(f"GEMINI_API_KEY_{i}", "") for i in range(10, 1, -1)]
VOCES = [("1", "Felipe", "voice_8cpbu1bdppu8", [PROPIA]), ("2", "Fenrir", "Fenrir", ALTAS), ("3", "Puck", "Puck", ALTAS),
         ("4", "Orus", "Orus", ALTAS), ("5", "Charon", "Charon", ALTAS)]
os.makedirs("/tmp/muestras", exist_ok=True)
for num, nombre, voz, claves in VOCES:
    cuerpo = {"contents": [{"role": "user", "parts": [{"text": TEXTO, "speech_metadata": {"style": ESTILO}}]}],
              "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voz}}}}
    pcm = b""
    for modelo in ("gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"):
        for k, clave in enumerate(c for c in claves if c):
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent", data=json.dumps(cuerpo).encode(), method="POST",
                                         headers={"x-goog-api-key": clave, "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    for p in json.loads(r.read())["candidates"][0]["content"]["parts"]:
                        d = (p.get("inlineData") or p.get("inline_data") or {}).get("data")
                        if d:
                            raw = base64.b64decode(d); pcm += raw[44:] if raw[:4] == b"RIFF" else raw
                break
            except urllib.error.HTTPError as e:
                print(nombre, modelo, "clave", k, e.code, e.read()[:200], flush=True); time.sleep(5)
        if pcm:
            break
    if not pcm:
        print(f"::warning::sin muestra de {nombre}"); continue
    open("/tmp/m.wav", "wb").write(b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 24000, 48000, 2, 16) + b"data" + struct.pack("<I", len(pcm)) + pcm)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/m.wav", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "48000", "-b:a", "160k", f"/tmp/muestras/Voz {num} {nombre}.mp3"], check=True)

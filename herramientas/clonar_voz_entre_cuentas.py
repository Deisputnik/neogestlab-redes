#!/usr/bin/env python3
"""Copia una voz clonada (la del dueño) de la cuenta de ElevenLabs que la tiene a la que no la ve, usando sus MUESTRAS ORIGINALES.

ElevenLabs no permite exportar ni mover una voz clonada entre cuentas, pero sí descargar las muestras con las que se clonó
(GET /v1/voices/{id} -> samples; GET /v1/voices/{id}/samples/{sample}/audio) y volver a clonar con ellas en la otra cuenta
(POST /v1/voices/add). Es la voz del propio dueño (autorizó el clonado). No imprime nunca las claves; solo el id nuevo.

Entorno: ELEVEN_KEY_A, ELEVEN_KEY_B, ELEVEN_KEY_C (secretos de las cuentas), VOZ_ID (id de la voz origen), NOMBRE (nombre de la copia).
Con SOLO_MIRAR=1 no crea nada: solo lista las muestras que hay."""
import json, os, sys, uuid, urllib.request, urllib.error

VOZ = os.environ["VOZ_ID"]
NOMBRE = os.environ.get("NOMBRE", "Jambo clon")
SOLO_MIRAR = os.environ.get("SOLO_MIRAR") == "1"


def pedir(clave, ruta, datos=None, cabeceras=None, bruto=False):
    h = {"xi-api-key": clave}
    h.update(cabeceras or {})
    r = urllib.request.Request("https://api.elevenlabs.io" + ruta, data=datos, headers=h)
    with urllib.request.urlopen(r, timeout=120) as x:
        cuerpo = x.read()
    return cuerpo if bruto else json.loads(cuerpo)


def ve_voz(clave):
    try:
        pedir(clave, f"/v1/voices/{VOZ}")
        return True
    except Exception:
        return False


def main():
    claves = [c for c in (os.environ.get(x, "").strip() for x in ("ELEVEN_KEY_A", "ELEVEN_KEY_B", "ELEVEN_KEY_C")) if c]
    origen = [c for c in claves if ve_voz(c)]
    destino = [c for c in claves if not ve_voz(c)]
    if not origen:
        print("Ninguna clave ve la voz origen."); sys.exit(1)
    if not destino:
        print("Todas las cuentas ya ven esa voz: nada que copiar."); return
    o, d = origen[0], destino[0]
    info = pedir(o, f"/v1/voices/{VOZ}")
    muestras = info.get("samples") or []
    print(f"Voz origen: {info.get('name')} ({info.get('category')}) · muestras guardadas: {len(muestras)}")
    for m in muestras:
        print(f"  muestra {m.get('sample_id')} · {m.get('file_name')} · {m.get('mime_type')} · {m.get('size_bytes')} bytes · {m.get('duration_secs')} s")
    if not muestras:
        print("La cuenta origen no conserva muestras (se grabó o subió otra vez): hay que subirlas a mano a la cuenta destino."); sys.exit(2)
    if SOLO_MIRAR:
        return
    archivos = []
    for m in muestras:
        audio = pedir(o, f"/v1/voices/{VOZ}/samples/{m['sample_id']}/audio", bruto=True)
        archivos.append((m.get("file_name") or f"{m['sample_id']}.mp3", m.get("mime_type") or "audio/mpeg", audio))
        print(f"  descargada {m['sample_id']}: {len(audio)} bytes")
    lim = uuid.uuid4().hex
    partes = []
    for k, v in (("name", NOMBRE), ("description", "Voz del dueño (Neogest Lab) copiada con sus muestras originales"), ("remove_background_noise", "false")):
        partes.append((f'--{lim}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n').encode())
    for nombre, mime, audio in archivos:
        partes.append((f'--{lim}\r\nContent-Disposition: form-data; name="files"; filename="{nombre}"\r\nContent-Type: {mime}\r\n\r\n').encode() + audio + b"\r\n")
    partes.append(f"--{lim}--\r\n".encode())
    try:
        res = pedir(d, "/v1/voices/add", datos=b"".join(partes), cabeceras={"Content-Type": f"multipart/form-data; boundary={lim}"})
    except urllib.error.HTTPError as e:
        print("No se pudo crear la voz en la cuenta destino:", e.code, e.read().decode()[:400]); sys.exit(3)
    print("VOZ NUEVA CREADA en la cuenta destino · voice_id =", res.get("voice_id"))


main()

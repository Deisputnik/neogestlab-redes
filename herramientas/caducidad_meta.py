"""Dice cuándo caducan PAGE_TOKEN y FACEBOOK_PAGE_TOKEN. Nunca imprime la clave: solo tipo, validez y fechas."""
import datetime as dt, json, os, urllib.parse, urllib.request


def fecha(s):
    return "no caduca" if not s else dt.datetime.fromtimestamp(s, dt.timezone.utc).isoformat()


for nombre in ("PAGE_TOKEN", "FACEBOOK_PAGE_TOKEN"):
    t = os.environ.get(nombre, "").strip()
    if not t:
        print(f"{nombre}: vacío"); continue
    try:
        u = "https://graph.facebook.com/debug_token?" + urllib.parse.urlencode({"input_token": t, "access_token": t})
        d = json.load(urllib.request.urlopen(u, timeout=30))["data"]
        print(f"{nombre}: tipo={d.get('type')} válido={d.get('is_valid')} caduca={fecha(d.get('expires_at'))} datos_hasta={fecha(d.get('data_access_expires_at'))} permisos={len(d.get('scopes', []))}")
    except Exception as e:
        print(f"{nombre}: no se pudo comprobar ({type(e).__name__} {getattr(e, 'code', '')})")

"""Efectos de sonido propios de Rosendo, sintetizados con numpy (sin muestras ajenas, sin licencias).

  python3 sfx.py <salida.wav>     # guarda una hoja de prueba con todos los efectos
Cada función devuelve un array float32 mono a 48 kHz con el pico ya ajustado para ir por debajo de la voz.
"""
import sys, wave
import numpy as np

SR = 48000


def _t(d):
    return np.arange(int(d*SR))/SR


def _barrido(ruido, f0, f1, q):
    """Filtro paso banda de variable de estado cuya frecuencia central va de f0 a f1 (barrido tipo «whoosh»)."""
    n = len(ruido); f = np.geomspace(f0, f1, n); k = 2*np.sin(np.pi*np.minimum(f, SR*0.2)/SR)
    out = np.empty(n, np.float32); lo = bp = 0.0; damp = 1.0/q
    for i in range(n):
        lo += k[i]*bp; hi = ruido[i]-lo-damp*bp; bp += k[i]*hi; out[i] = bp
    return out


def _norm(x, pico):
    return (x/(np.max(np.abs(x))+1e-9)*pico).astype(np.float32)


def whoosh(d=0.5, f0=350, f1=3800, pico=0.20, semilla=1):
    r = np.random.default_rng(semilla); t = _t(d)
    y = _barrido(r.standard_normal(len(t)).astype(np.float32), f0, f1, 1.6)
    env = np.sin(np.pi*np.clip(t/d, 0, 1)**0.8)**2
    return _norm(y*env, pico)


def swish(d=0.3, pico=0.30, semilla=2):
    """Roce suave para los fundidos normales."""
    return whoosh(d, 900, 5200, pico, semilla)


def barrido(d=0.42, pico=0.50, semilla=3):
    """Barrido de cámara: más grave al empezar y con cola que se abre."""
    r = np.random.default_rng(semilla); t = _t(d)
    y = _barrido(r.standard_normal(len(t)).astype(np.float32), 220, 6500, 1.2)
    env = (t/d)**1.4*np.exp(-2.2*(t/d)**3)
    return _norm(y*env, pico)


def golpe(d=0.55, pico=0.42, semilla=4):
    """Golpe grave con clic: cada corte «de impacto»."""
    r = np.random.default_rng(semilla); t = _t(d)
    f = 48+70*np.exp(-t*24); fase = 2*np.pi*np.cumsum(f)/SR
    y = np.sin(fase)*np.exp(-t*9)
    clic = r.standard_normal(len(t))*np.exp(-t*140)*0.5
    return _norm(np.tanh(1.8*(y+clic)), pico)


def destello(d=0.5, pico=0.36, semilla=5):
    """Chispa brillante, para el corte con destello de luz."""
    r = np.random.default_rng(semilla); t = _t(d)
    f = 3200*np.exp(-t*3.2)+900; fase = 2*np.pi*np.cumsum(f)/SR
    y = np.sin(fase)*np.exp(-t*8)+0.45*np.sin(2*fase)*np.exp(-t*12)
    ruido = np.diff(r.standard_normal(len(t)+1))*np.exp(-t*10)*0.5   # agudos
    return _norm(y+ruido, pico)


def pulso(d=0.3, pico=0.22):
    """Tic-tac seco para los cortes rápidos (marca el ritmo sin tapar la voz)."""
    t = _t(d); y = np.sin(2*np.pi*1500*t)*np.exp(-t*60)+0.4*np.sin(2*np.pi*600*t)*np.exp(-t*45)
    return _norm(y, pico)


def gancho(d=1.3, pico=0.46, semilla=6):
    """Impacto del segundo 0: boom profundo, crujido y cola grave que se cierra."""
    r = np.random.default_rng(semilla); t = _t(d)
    f = 38+160*np.exp(-t*16); fase = 2*np.pi*np.cumsum(f)/SR
    boom = np.sin(fase)*np.exp(-t*3.4)
    crujido = r.standard_normal(len(t))*np.exp(-t*55)*0.8
    cola = _barrido(r.standard_normal(len(t)).astype(np.float32), 2600, 140, 1.4)*np.exp(-t*4.5)*0.9
    return _norm(np.tanh(1.5*(boom+crujido+0.35*cola/ (np.max(np.abs(cola))+1e-9))), pico)


EFECTOS = {"fundido": swish, "barrido": barrido, "golpe": golpe, "destello": destello, "pulso": pulso, "gancho": gancho}


def pista(eventos, dur):
    """eventos: [(segundo, nombre, ganancia)]. Devuelve la pista mono completa."""
    out = np.zeros(int(dur*SR)+SR, np.float32)
    for s, nombre, g in eventos:
        e = EFECTOS[nombre]()*g; i = max(int(s*SR), 0)
        if i >= len(out): continue
        e = e[:len(out)-i]; out[i:i+len(e)] += e
    return np.clip(out[:int(dur*SR)], -1, 1)


def guarda(x, ruta):
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x*32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    ev = [(0.0, "gancho", 1.0), (2.0, "fundido", 1.0), (3.0, "barrido", 1.0), (4.0, "golpe", 1.0),
          (5.0, "destello", 1.0), (6.0, "pulso", 1.0)]
    guarda(pista(ev, 7.5), sys.argv[1] if len(sys.argv) > 1 else "sfx_prueba.wav")

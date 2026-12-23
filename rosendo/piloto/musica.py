"""Música original de Rosendo (compuesta nota a nota, sin muestras ajenas salvo el banco FluidR3, licencia MIT).
python3 musica.py <episodio 1..n> <segundos> <final_voz> <salida.wav>"""
import random, subprocess, sys, mido
SF = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
# Tres estilos más para las segundas versiones: swing, tango y misterio. (nombre, pulsos por minuto, tono, instrumentos, rueda de acordes, escala)
ESTILOS = {
    1: ("swing", (132, 140, 126), [11, 32, 59, 0, 71], [("Am", 45, [60, 64, 69]), ("D7", 38, [60, 66, 69]), ("G", 43, [59, 62, 67]), ("C", 36, [60, 64, 67]),
        ("F", 41, [60, 65, 69]), ("Dm", 38, [62, 65, 69]), ("E7", 40, [59, 64, 68]), ("E7", 40, [59, 62, 68])], [69, 72, 74, 75, 76, 79, 81]),
    2: ("tango", (108, 114, 104), [45, 32, 23, 0, 40], [("Dm", 38, [62, 65, 69]), ("Dm", 38, [62, 65, 69]), ("A7", 45, [61, 64, 67]), ("Dm", 38, [62, 65, 69]),
        ("Gm", 43, [62, 67, 70]), ("Dm", 38, [62, 65, 69]), ("E7", 40, [62, 64, 68]), ("A7", 45, [61, 64, 67])], [69, 70, 73, 74, 76, 77, 81]),
    3: ("misterio", (104, 112, 98), [27, 32, 11, 8, 70], [("Em", 40, [64, 67, 71]), ("Em", 40, [64, 67, 73]), ("C", 36, [64, 67, 72]), ("B7", 47, [63, 66, 69]),
        ("Em", 40, [64, 67, 71]), ("Am", 45, [64, 69, 72]), ("F#", 42, [64, 66, 70]), ("B7", 47, [63, 66, 69])], [71, 74, 75, 76, 79, 81, 83]),
}
def notas_estilo(ep, total, estilo, nota):
    """Escribe la pieza del estilo pedido con nota(pulso, canal, tono, fuerza, duración)."""
    nombre, _, _, rueda, escala = ESTILOS[estilo]; rnd = random.Random(ep*113+estilo); motivo = [rnd.choice(escala) for _ in range(6)]
    for b in range(total):
        comp, p = b//4, b % 4; _, bajo, acorde = rueda[comp % len(rueda)]; sig = rueda[(comp+1) % len(rueda)][1]
        tercera = min(acorde, key=lambda n: (n-bajo-3) % 12)
        if nombre == "swing":     # bajo que camina, platillo con balanceo y vibráfono a contratiempo
            nota(b, 1, [bajo, bajo+(tercera-bajo) % 12, bajo+7, sig+(1 if rnd.random() < 0.5 else -1)][p], 78, 0.9)
            nota(b, 9, 51, 34 if p % 2 else 26, 0.2)
            if p % 2: nota(b+0.66, 9, 51, 24, 0.2); nota(b, 9, 44, 34, 0.1)
            if p == 1: [nota(b+0.66, 0, n, 50, 0.4) for n in acorde]
            if p == 3 and rnd.random() < 0.6: [nota(b, 0, n, 42, 0.3) for n in acorde]
        elif nombre == "tango":   # 3-3-2 en el bajo y pizzicato marcado
            if p == 0: [nota(b+x, 1, n, 82, 0.6) for x, n in ((0, bajo), (1.5, bajo), (3, bajo+7 if bajo < 43 else bajo-5))]
            [nota(b, 0, n, 60 if p % 2 == 0 else 44, 0.3) for n in acorde]
            if p == 3: nota(b+0.5, 9, 37, 26, 0.1)
        else:                     # misterio: bajo a saltos cortos, guitarra apagada y bongós
            if p in (0, 2): nota(b, 1, bajo, 80, 0.4); nota(b+0.5, 1, bajo+(7 if p else 0), 60, 0.3)
            nota(b+0.5, 0, acorde[(b*2+1) % 3]-12, 52, 0.3); nota(b, 0, acorde[b % 3]-12, 58, 0.3)
            nota(b, 9, 60 if p % 2 else 61, 30, 0.1); nota(b+0.5, 9, 60, 20, 0.1)
        if comp % 2 == 1 or comp % 8 == 6:   # la melodía responde un compás sí y otro no: deja sitio a la voz
            ch = 2 if (comp//4) % 2 == 0 else 4
            n = min((acorde[k]+12*o for k in range(3) for o in (0, 1)), key=lambda x: abs(x-motivo[(b+comp) % 6])) if p in (0, 2) else motivo[(b+comp) % 6]
            if p != 3 or rnd.random() < 0.5: nota(b+(0 if p % 2 == 0 else 0.33), ch, n-(12 if ch == 4 else 0), 54, 0.8 if p % 2 == 0 else 0.45)
def normal(ep, tr, total, rnd, rueda, ac, escala, nota):
    for k, n in enumerate([74, 77, 81]): nota(k*0.25, 3, n+tr, 80, 0.5)  # arranque: campanillas en el segundo 0
    for b in range(total):
        bajo, acorde = ac[rueda[(b//4) % len(rueda)]]; p = b % 4
        if p in (0, 2): nota(b, 1, bajo+tr-(5 if p == 2 else 0), 74, 0.8)
        else:
            for n in acorde: nota(b, 0, n+tr, 58, 0.45)
        if p == 3 and rnd.random() < 0.5: nota(b+0.66, 0, acorde[0]+tr+12, 46, 0.3)
        nota(b+0.66, 9, 76 if p % 2 else 77, 24, 0.2)  # caja china, con balanceo
        if (b//4) % 2 == 1:  # el clarinete (o fagot) responde un compás de cada dos
            ch = 2 if (b//8) % 2 == 0 else 4
            n = rnd.choice(acorde)+(0 if ch == 2 else -12) if p in (0, 2) else rnd.choice(escala)-(0 if ch == 2 else 12)
            if p != 3 or rnd.random() < 0.5: nota(b, ch, n+tr, 52, 0.55 if p % 2 else 0.9)
def compone(ep, dur, fin, salida, estilo=0):
    rnd = random.Random(ep*71); bpm = [92, 100, 84, 96, 88][(ep-1) % 5]; tr = [0, 2, -2, 3, -4][(ep-1) % 5]
    TPB = 480; beat = 60/bpm; ev = []
    def nota(t, ch, n, v, d):  # t y d en pulsos
        ev.append((int(t*TPB), mido.Message("note_on", channel=ch, note=n, velocity=v))); ev.append((int((t+d)*TPB), mido.Message("note_off", channel=ch, note=n, velocity=0)))
    if estilo: bpm = ESTILOS[estilo][1][ep % 3]; beat = 60/bpm; tr = [0, 2, -2, 1, -3][ep % 5]
    for ch, prog in enumerate(ESTILOS[estilo][2] if estilo else [45, 32, 71, 8, 70]):  # pizzicato, contrabajo, clarinete, celesta, fagot
        ev.append((0, mido.Message("program_change", channel=ch, program=prog)))
    ac = {"Dm": (38, [62, 65, 69]), "Gm": (43, [62, 67, 70]), "A7": (45, [61, 64, 67]), "Bb": (46, [62, 65, 70]), "C": (48, [60, 64, 67])}
    rueda = [["Dm", "Gm", "A7", "Dm", "Bb", "Gm", "A7", "A7"], ["Dm", "Bb", "Gm", "A7", "Dm", "C", "Bb", "A7"]][ep % 2]
    escala = [62, 64, 65, 67, 69, 70, 73, 74, 76, 77]
    if estilo: notas_estilo(ep, int(fin/beat), estilo, lambda t, ch, n, v, d: nota(t, ch, n+(0 if ch == 9 else tr), v, d))
    else: normal(ep, tr, int(fin/beat), rnd, rueda, ac, escala, nota)
    t = fin/beat  # cierre: acorde final al acabar la voz
    cierre = [(rueda_[1], 1), *((n, 0) for n in rueda_[2]), (rueda_[2][0]+12, 3), (rueda_[2][2]+12, 3)] if (rueda_ := ESTILOS[estilo][3][0] if estilo else None) else [(38, 1), (62, 0), (65, 0), (69, 0), (74, 3), (81, 3)]
    for n, ch in cierre: nota(t, ch, n+tr, 92, 3)
    mid = mido.MidiFile(ticks_per_beat=TPB); tk = mido.MidiTrack(); mid.tracks.append(tk)
    tk.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))); ant = 0
    for t, m in sorted(ev, key=lambda e: (e[0], e[1].type == "note_on")):
        tk.append(m.copy(time=t-ant)); ant = t
    mid.save(salida+".mid")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "48000", "-F", salida+".raw.wav", SF, salida+".mid"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", salida+".raw.wav", "-af", f"apad,atrim=0:{dur},loudnorm=I=-27:TP=-6,afade=t=out:st={dur-0.6}:d=0.6", "-ar", "48000", salida], check=True)
if __name__ == "__main__":
    compone(int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])

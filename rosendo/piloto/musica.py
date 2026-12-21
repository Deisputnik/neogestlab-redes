"""Música original de Rosendo (compuesta nota a nota, sin muestras ajenas salvo el banco FluidR3, licencia MIT).
python3 musica.py <episodio 1..n> <segundos> <final_voz> <salida.wav>"""
import random, subprocess, sys, mido
SF = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
def compone(ep, dur, fin, salida):
    rnd = random.Random(ep*71); bpm = [92, 100, 84, 96, 88][(ep-1) % 5]; tr = [0, 2, -2, 3, -4][(ep-1) % 5]
    TPB = 480; beat = 60/bpm; ev = []
    def nota(t, ch, n, v, d):  # t y d en pulsos
        ev.append((int(t*TPB), mido.Message("note_on", channel=ch, note=n, velocity=v))); ev.append((int((t+d)*TPB), mido.Message("note_off", channel=ch, note=n, velocity=0)))
    for ch, prog in enumerate([45, 32, 71, 8, 70]):  # pizzicato, contrabajo, clarinete, celesta, fagot
        ev.append((0, mido.Message("program_change", channel=ch, program=prog)))
    ac = {"Dm": (38, [62, 65, 69]), "Gm": (43, [62, 67, 70]), "A7": (45, [61, 64, 67]), "Bb": (46, [62, 65, 70]), "C": (48, [60, 64, 67])}
    rueda = [["Dm", "Gm", "A7", "Dm", "Bb", "Gm", "A7", "A7"], ["Dm", "Bb", "Gm", "A7", "Dm", "C", "Bb", "A7"]][ep % 2]
    escala = [62, 64, 65, 67, 69, 70, 73, 74, 76, 77]
    for k, n in enumerate([74, 77, 81]): nota(k*0.25, 3, n+tr, 80, 0.5)  # arranque: campanillas en el segundo 0
    total = int(fin/beat)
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
    t = fin/beat  # cierre: acorde final al acabar la voz
    for n, ch in [(38, 1), (62, 0), (65, 0), (69, 0), (74, 3), (81, 3)]: nota(t, ch, n+tr, 92, 3)
    mid = mido.MidiFile(ticks_per_beat=TPB); tk = mido.MidiTrack(); mid.tracks.append(tk)
    tk.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm))); ant = 0
    for t, m in sorted(ev, key=lambda e: (e[0], e[1].type == "note_on")):
        tk.append(m.copy(time=t-ant)); ant = t
    mid.save(salida+".mid")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "48000", "-F", salida+".raw.wav", SF, salida+".mid"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", salida+".raw.wav", "-af", f"apad,atrim=0:{dur},loudnorm=I=-27:TP=-6,afade=t=out:st={dur-0.6}:d=0.6", "-ar", "48000", salida], check=True)
if __name__ == "__main__":
    compone(int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4])

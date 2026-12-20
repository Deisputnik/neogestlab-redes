"""Ajusta el spec del motor con los controles del dueño (pantalla «Personajes»).
Uso: inyectar_extra.py <eps.json> <spec.json>
- personajes_extra: personajes NUEVOS (el motor los dibuja solo si el spec trae esta clave; el flujo nunca la trae).
- calidad_dibujo: «mejorada» activa la luz y el borde de luz de los personajes (opcional, solo laboratorio).
- personajes_pausados: se quitan de los planos fijos que añade el flujo (p. ej. Felipe en el cierre de Neo).
Sin controles, no toca nada."""
import json, sys

ep = json.load(open(sys.argv[1], encoding="utf-8"))[0]
ex, pau, cal = ep.get("personajes_extra"), set(ep.get("personajes_pausados") or []), ep.get("calidad_dibujo")
if ex or pau or cal:
    sp = json.load(open(sys.argv[2], encoding="utf-8"))
    if ex:
        sp["personajes_extra"] = ex
        print("personajes nuevos en el spec:", ", ".join(ex))
    if cal:
        sp["calidad_dibujo"] = cal
        print("dibujo mejorado activado")
    quitados = 0
    for sc in sp.get("scenes") or []:
        chars = sc.get("characters")
        if pau and isinstance(chars, list):
            nuevos = [c for c in chars if c.get("who") not in pau]
            if len(nuevos) != len(chars) and nuevos:
                quitados += len(chars) - len(nuevos)
                sc["characters"] = nuevos
    if quitados:
        print("personajes pausados quitados de planos fijos:", quitados)
    json.dump(sp, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False)

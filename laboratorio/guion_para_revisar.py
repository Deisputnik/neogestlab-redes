#!/usr/bin/env python3
"""Guion para revisar (orden del dueño 19/12/2026): convierte el eps.json que ha escrito Gemini en las líneas que la app del Laboratorio
enseña editables antes de hacer el vídeo. Uso: guion_para_revisar.py eps.json salida.guion.json"""
import json
import sys

ep = json.load(open(sys.argv[1], encoding="utf-8"))[0]
lineas = []
for e in ep.get("escenas") or []:
    v = str(e.get("t") or e.get("v") or "").strip()
    if not e.get("h") or not v:
        continue
    lineas.append({"h": e["h"], "v": v, "t": v, "emo": e.get("emo") or "normal", **({"set": e["set"]} if e.get("set") else {})})
json.dump({"ok": True, "titulo": ep.get("titulo_fijo") or "", "moraleja": ep.get("moraleja") or "", "set": ep.get("set") or "", "lineas": lineas},
          open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"guion para revisar: {len(lineas)} líneas")

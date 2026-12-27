import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comentario_resumen as cr  # noqa: E402

POST = {"texto": "Cuando dices que sí\nMándaselo a quien firma.\n¿Quién es así en tu casa? Contesta con un nombre.",
        "comentario_fijado": "¿Quién es así en tu casa? Contesta con un nombre. Episodio completo en el perfil de @neogestlab",
        "youtube": {"descripcion": "Cuando dices que sí\nHumor negro de ficción: Felipe contrata un seguro. Todo un mundo de apps: https://x"}}


def test_texto():
    t = cr.texto_comentario(POST)
    assert "¿Quién es así en tu casa? Contesta con un nombre." in t
    assert "📌" not in t and "❓" not in t and "http" not in t and "perfil" not in t and "#" not in t
    assert cr.texto_comentario({**POST, "comentario": "Yo soy el primero 😅 ¿Y tú?"}) == "Yo soy el primero 😅 ¿Y tú?"


def test_rosendo():
    t = cr.texto_rosendo({"idioma": "es", "descripcion": "Un día no basta. ¿Cuántos duró? #filosofia\n\nFicción."})
    assert "¿Cuántos duró?" in t and "#" not in t and "Un día no basta" not in t


def test_no_repite(tmp_path, monkeypatch):
    carpeta = tmp_path / "publicados" / "a"
    carpeta.mkdir(parents=True)
    (carpeta / "post.json").write_text(json.dumps(POST))
    (carpeta / "resultado.json").write_text(json.dumps({"media_id": "1", "publicado": "2026-12-28T10:00:00+00:00"}))
    monkeypatch.setattr(cr, "RAIZ", str(tmp_path))
    monkeypatch.setattr(cr, "ESTADO", str(tmp_path / "estado.json"))
    enviados = []
    ahora = datetime(2026, 12, 28, 11, tzinfo=timezone.utc)
    for _ in range(2):
        cr.comentar(lambda i, t: enviados.append(i), log=lambda m: None, ahora=ahora)
    assert enviados == ["1"]


def test_sabias_que():
    desc = "¿Sabías que las nutrias duermen juntas? Neo lo explica y Felipe lo compara con el bar. Todo un mundo de apps: https://x\nSiguiente: otro"
    assert cr.resumen({"youtube": {"descripcion": desc}}) == "Neo lo explica y Felipe lo compara con el bar."

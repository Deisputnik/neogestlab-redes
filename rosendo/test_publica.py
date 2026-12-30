import datetime as dt
import publica as p


def t(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=p.ZONA)


def test_huecos_tres_al_dia_por_canal():
    f = lambda d: d.strftime("%Y-%m-%dT%H:%M")
    assert f(p.siguiente_hueco(t("2026-12-22T00:40"), set(), "es")) == "2026-12-22T13:30"
    assert f(p.siguiente_hueco(t("2026-12-22T00:40"), {"2026-12-22T13:30", "2026-12-22T19:00"}, "es")) == "2026-12-22T21:30"
    assert f(p.siguiente_hueco(t("2026-12-22T20:00"), set(), "es")) == "2026-12-23T13:30"   # 21:30 queda a menos de 2 h
    assert f(p.siguiente_hueco(t("2026-12-22T00:40"), set(), "en")) == "2026-12-22T18:00"
    assert f(p.siguiente_hueco(t("2026-12-22T22:00"), set(), "en")) == "2026-12-23T02:00"


def test_utc_invierno_y_verano():
    assert p.en_utc(t("2026-12-23T19:00")) == "2026-12-23T18:00:00Z"
    assert p.en_utc(t("2027-07-02T19:00")) == "2027-07-02T17:00:00Z"


def test_pendientes_reprograma_lo_pasado_y_respeta_la_ventana():
    a = {"episodios": [
        {"estado": "pendiente", "idioma": "es", "fecha": "2026-12-01T19:00"},
        {"estado": "programado", "idioma": "es", "fecha": "2026-12-23T19:00"},
        {"estado": "pendiente", "idioma": "es", "fecha": "2027-03-01T19:00"},
    ]}
    lista = p.pendientes(a, t("2026-12-21T18:00"))
    assert [e["fecha"] for e in lista] == ["2026-12-21T21:30"]


def _agenda(tmp_path, monkeypatch, handle):
    import json
    a = {"canales": {"es": "@filosofiaenloshuesos"}, "episodios": [
        {"slug": "x", "idioma": "es", "estado": "pendiente", "titulo": "T", "descripcion": "D",
         "fecha": (dt.datetime.now(p.ZONA) + dt.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M")}]}
    ruta = tmp_path / "agenda.json"
    ruta.write_text(json.dumps(a))
    subidas = []
    monkeypatch.setattr(p, "AGENDA", str(ruta))
    monkeypatch.setattr(p, "acceso", lambda i: "tok")
    monkeypatch.setattr(p, "canal", lambda tok: (handle, "UU"))
    monkeypatch.setattr(p, "ya_subidos", lambda tok, l: {})
    monkeypatch.setattr(p, "revisar", lambda agenda, ahora: 0)
    monkeypatch.setattr(p, "producir", lambda slug: "v.mp4")
    monkeypatch.setattr(p, "subir", lambda tok, v, e: subidas.append(e["slug"]) or "ID")
    return lambda: json.loads(ruta.read_text())["episodios"][0], subidas


def test_no_sube_a_un_canal_que_no_es_el_suyo(tmp_path, monkeypatch):
    leer, subidas = _agenda(tmp_path, monkeypatch, "@neogestlab")
    assert p.main(False) == 1 and subidas == [] and leer()["estado"] == "pendiente"


def test_sube_y_marca_programado(tmp_path, monkeypatch):
    leer, subidas = _agenda(tmp_path, monkeypatch, "@FilosofiaEnLosHuesos")
    assert p.main(False) == 0 and subidas == ["x"] and leer()["estado"] == "programado"


def test_revisar_corrige_la_hora_y_detecta_lo_que_falta(monkeypatch):
    ahora = t("2026-12-21T18:00")
    a = {"canales": {"es": "@c"}, "episodios": [
        {"slug": s, "idioma": "es", "estado": "programado", "titulo": s, "fecha": f}
        for s, f in (("bien", "2026-12-23T19:00"), ("hora", "2026-12-25T19:00"), ("falta", "2026-12-28T19:00"))]}
    monkeypatch.setattr(p, "acceso", lambda i: "tok")
    monkeypatch.setattr(p, "canal", lambda tok: ("@c", "UU"))
    monkeypatch.setattr(p, "ya_subidos", lambda tok, l: {"bien": "1", "hora": "2"})
    base = {"uploadStatus": "processed", "privacyStatus": "private"}
    monkeypatch.setattr(p, "estado_videos", lambda tok, ids: {
        "1": {"status": {**base, "publishAt": "2026-12-23T18:00:00Z"}},
        "2": {"status": {**base, "publishAt": "2026-12-25T10:00:00Z"}}})
    cambios = []
    monkeypatch.setattr(p, "reprogramar", lambda tok, vid, d: cambios.append((vid, p.en_utc(d))))
    assert p.revisar(a, ahora) == 1
    assert cambios == [("2", "2026-12-25T18:00:00Z")]
    assert a["episodios"][0]["video_id"] == "1"


def test_sin_cupo_no_es_fallo(monkeypatch):
    cupo = 'YouTube HTTP 403: {"error": {"message": "you have exceeded your <a href=\\"/youtube/data/getting-started#quota\\">quota</a>"'
    assert p.youtube.sin_cupo(RuntimeError(cupo))
    assert not p.youtube.sin_cupo(RuntimeError("YouTube HTTP 403: forbidden"))

    def falla(idioma):
        raise RuntimeError(cupo)
    monkeypatch.setattr(p, "acceso", falla)
    assert p.revisar({"canales": {"es": "@x", "en": "@y"}, "episodios": []}, t("2026-12-29T12:00")) == 0


def test_revisar_no_falla_si_sale_mientras_corre_la_pasada(monkeypatch):
    """`ahora` es la hora de arranque: un vídeo que publica YouTube durante la pasada no es un fallo."""
    hora = p.dt.datetime.now(p.ZONA).replace(second=0, microsecond=0) - p.dt.timedelta(minutes=1)
    a = {"canales": {"es": "@x"}, "episodios": [{"slug": "s", "idioma": "es", "estado": "programado",
         "video_id": "1", "titulo": "t", "fecha": hora.strftime("%Y-%m-%dT%H:%M")}]}
    monkeypatch.setattr(p, "acceso", lambda i: "tok")
    monkeypatch.setattr(p, "canal", lambda tok: ("@x", "lista"))
    monkeypatch.setattr(p, "ya_subidos", lambda tok, l: {})
    monkeypatch.setattr(p, "inventario", lambda *x: None)
    monkeypatch.setattr(p, "estado_videos", lambda tok, ids: {
        "1": {"status": {"privacyStatus": "public", "uploadStatus": "processed"}}})
    assert p.revisar(a, hora - p.dt.timedelta(minutes=8)) == 0

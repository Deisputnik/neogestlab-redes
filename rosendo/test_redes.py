import datetime as dt
import redes as r

UTC = dt.timezone.utc
C = {"ig": "instagram", "tk": "tiktok"}


def t(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=r.ZONA)


def ep(slug, fecha, **k):
    return {"slug": slug, "idioma": "es", "estado": "programado", "fecha": fecha, "titulo": "T", "descripcion": "D #a #shorts\n\nIA.", **k}


def lista(eps, cola, ahora="2026-12-23T10:00", hay=("a", "b")):
    return [(e["slug"], c, tipo, h.strftime("%d %H:%M")) for e, c, tipo, h in r.plan({"episodios": eps}, C, {"ig": {}, "tk": {}, **cola}, t(ahora), hay)]


def test_reel_mas_historia_y_tiktok_sin_historia():
    assert lista([ep("a", "2026-12-23T21:30")], {}) == [("a", "ig", "reel", "23 21:30"), ("a", "tk", "reel", "23 21:30"), ("a", "ig", "story", "23 21:45")]


def test_lo_ya_programado_o_enviado_no_se_repite():
    h, s = t("2026-12-23T21:30").astimezone(UTC), t("2026-12-23T21:45").astimezone(UTC)
    assert lista([ep("a", "2026-12-23T21:30")], {"ig": {h: "scheduled", s: "scheduled"}, "tk": {h: "sent"}}) == []


def test_lo_fallido_se_repite_una_hora_despues():
    h, s = t("2026-12-23T13:30").astimezone(UTC), t("2026-12-23T13:45").astimezone(UTC)
    cola = {"ig": {h: "error", s: "sent"}, "tk": {h: "sent"}}
    assert lista([ep("a", "2026-12-23T13:30")], cola, "2026-12-23T13:55") == [("a", "ig", "reel", "23 14:30")]
    cola["ig"][t("2026-12-23T14:30").astimezone(UTC)] = "sent"
    assert lista([ep("a", "2026-12-23T13:30")], cola, "2026-12-23T14:50") == []


def test_tope_del_plan_gratuito():
    llena = {t(f"2026-12-23T{x}:00").astimezone(UTC): "scheduled" for x in range(11, 20)}
    assert [x[1:3] for x in lista([ep("a", "2026-12-23T21:30")], {"ig": llena})] == [("ig", "reel"), ("tk", "reel")]


def test_solo_espanol_programado_y_con_video():
    assert lista([ep("a_en", "2026-12-23T21:30", idioma="en"), ep("b", "2026-12-23T21:30", estado="pendiente"), ep("z", "2026-12-23T21:30")], {}) == []


def test_solo_canales_de_rosendo():
    assert r.es_nuestro({"name": "Filosofía en los huesos", "service": "facebook"})
    assert r.es_nuestro({"name": "filosofiaenloshuesos", "service": "tiktok"})
    assert not r.es_nuestro({"name": "neogestlab", "service": "tiktok"})


def test_texto_sin_shorts():
    assert r.texto(ep("a", "2026-12-23T21:30")) == "T. D #a\n\nIA."


def test_facebook_no_repite_lo_programado_en_la_pagina():
    e = [ep("a", "2026-12-23T19:00"), ep("b", "2026-12-23T21:30")]
    p = r.plan({"episodios": e}, {"fb": "facebook"}, {"fb": {}}, t("2026-12-22T18:40"), ("a", "b"))
    assert [(x[0]["slug"], x[2]) for x in p] == [("b", "reel"), ("b", "story")]


def test_dos_cuentas_no_repiten_red(monkeypatch):
    monkeypatch.setattr(r, "gql", lambda c, **v: {"account": {"organizations": [{"id": "o"}]}} if "account" in c else
                        {"channels": [{"id": "x", "name": "filosofiaenloshuesos", "service": "tiktok"}]} if "channels(" in c else 1 / 0)
    monkeypatch.setattr(r, "leer_cola", lambda org, canales, ahora: {c: {} for c in canales})
    vistas = {"tiktok"}
    assert r.cuenta({"episodios": []}, t("2026-12-22T18:40"), (), True, vistas) == 0 and vistas == {"tiktok"}


def test_leer_cola_sin_filtro_de_fecha_que_devuelve_cero(monkeypatch):
    pedidos = []

    def gql(c, **v):
        pedidos.append(v["i"])
        return {"posts": {"edges": [{"node": {"channelId": "fb", "dueAt": "2026-12-23T20:30:00.000Z", "status": "scheduled"}}],
                          "pageInfo": {"hasNextPage": False, "endCursor": None}}}
    monkeypatch.setattr(r, "gql", gql)
    cola = r.leer_cola("o", ["fb"], t("2026-12-22T18:40"))
    assert "startDate" not in pedidos[0]["filter"]
    p = r.plan({"episodios": [ep("b", "2026-12-23T21:30")]}, {"fb": "facebook"}, cola, t("2026-12-22T18:40"), ("b",))
    assert [x[2] for x in p] == ["story"]


def test_lo_proximo_desplaza_a_lo_lejano_solo_si_se_puede_reponer():
    u = lambda x: t(x).astimezone(dt.timezone.utc)
    lejanos = [ep(f"l{i}", f"2026-12-26T{10 + i}:00") for i in range(9)]
    cola = {"tk": {**{u(e["fecha"]): "scheduled" for e in lejanos}, u("2026-12-26T23:00"): "scheduled"}}   # el de las 23:00 no es nuestro
    a = {"episodios": lejanos + [ep("ya", "2026-12-25T09:30"), ep("ya2", "2026-12-25T11:30")]}
    hay = {e["slug"] for e in a["episodios"]}
    q = r.apartar(a, {"tk": "tiktok"}, cola, t("2026-12-25T01:00"), hay)
    assert q == [("tk", u("2026-12-26T18:00")), ("tk", u("2026-12-26T17:00"))]
    for _, m in q:
        del cola["tk"][m]
    assert [x[0]["slug"] for x in r.plan(a, {"tk": "tiktok"}, cola, t("2026-12-25T01:00"), hay)] == ["ya", "ya2"]


def test_con_la_cola_al_dia_no_se_aparta_nada():
    e = [ep(f"n{i}", f"2026-12-25T{10 + i}:00") for i in range(12)]
    cola = {"tk": {t(x["fecha"]).astimezone(dt.timezone.utc): "scheduled" for x in e[:10]}}
    assert r.apartar({"episodios": e}, {"tk": "tiktok"}, cola, t("2026-12-25T01:00"), {x["slug"] for x in e}) == []

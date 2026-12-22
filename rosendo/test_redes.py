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

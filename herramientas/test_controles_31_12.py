"""Decisiones del 31/12/2026 sobre los controles: a) la lectura ve decorado y gestos; b) Neo en el canon; c) 2 de 3 y lo aprobado no se
relee; d) abre y cierra el Nene."""
import copy
import json
import os
import sys
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bucle45 as BU
import canon
import coherencia as CO

EP = {"_bucle": True, "_historia": True, "slug": "x", "set": "pasillo3d", "titulo_fijo": "CUANDO TITULO-SECRETO",
      "premisa_una_frase": "INTENCION-SECRETA", "resumen": "INTENCION-SECRETA",
      "escenas": [{"e": "gancho", "h": "jambo", "t": "¿Tú qué harías?", "gesto": [{"quien": "jambo", "que": "senala"}]},
                  {"e": "gag", "h": "padre", "t": "Uno, dos.", "gesto": [{"quien": "padre", "que": "reloj"}]},
                  {"e": "gag", "h": "jambo", "t": "Tres."},
                  {"e": "moraleja", "h": "neo", "t": "Se durmió él."}, {"e": "absurdo", "h": "jambo", "t": "¿Sabías que no?"}]}
BIEN = {"se_entiende": True, "replicas_que_no_se_entienden": [], "depende_de_algo_no_visto": [], "neo_sale_de_la_historia": True,
        "golpe_funciona": True, "historia_en_dos_frases": "pasa algo"}
MAL = {**BIEN, "depende_de_algo_no_visto": ["FRASE-RARA"]}


def lector(lecturas):
    cola = list(lecturas)

    def f(p):
        if p.startswith("El autor"):
            return json.dumps({"grado": "igual"})
        if p.startswith("Guion de"):
            return json.dumps({"letras": {}, "suenan_distinto": False, "por_que": "iguales"})
        if p.startswith("Eres el guardián"):
            return json.dumps({"respeta_canon": True})
        return json.dumps(cola.pop(0))
    return f


def test_la_lectura_recibe_decorado_y_gestos_y_nada_mas():
    p = CO.prompt_lector_bucle(EP)
    assert "pasillo con una puerta" in p and "reloj de bolsillo" in p and "señala" in p
    assert "SECRET" not in p
    assert set(BU.lista_gestos()) == set(CO.VISTO)


def test_neo_es_del_canon():
    assert "Neo es un robot" in canon.bloque() and "Neo es un robot" in CO.prompt_canon(EP)


def test_dos_de_tres_y_la_discrepante_se_copia(tmp_path):
    with mock.patch.object(CO, "APROBADOS", str(tmp_path / "a.json")), mock.patch.object(CO, "PARA_REVISAR", str(tmp_path / "r.md")), \
            mock.patch.object(BU, "horas_de_espera", return_value=6), mock.patch.object(canon, "errores", return_value=[]):
        v = CO.juzgar(EP, lector([BIEN, MAL, BIEN]))
        assert v["aprobado"] and [d["n"] for d in v["discrepantes"]] == [2]
        hoja = (tmp_path / "r.md").read_text(encoding="utf-8")
        assert "FRASE-RARA" in hoja and "Voces (aviso)" in hoja
        assert not CO.evaluar(EP, lector([BIEN, MAL, MAL]))["aprobado"]

        def nadie(p):
            raise AssertionError("un texto aprobado no se vuelve a leer")
        assert CO.juzgar(EP, nadie)["aprobado"]
        for cambia in (lambda e: e["escenas"][1].update(t="Uno, tres."), lambda e: e["escenas"][1].update(gesto=[])):
            otro = copy.deepcopy(EP)
            cambia(otro)
            assert CO.huella(otro) != CO.huella(EP)


def test_abre_y_cierra_el_nene():
    ep = copy.deepcopy(EP)
    assert not [x for x in BU.validar(ep) if x.startswith("bucle: abre") or x.startswith("bucle: cierra")]
    ep["escenas"][0]["h"] = "rosa"
    ep["escenas"][-1]["t"] = "¿Sabías que no…"
    assert any(x.startswith("bucle: abre el Nene") for x in BU.validar(ep))


def test_depende_de_algo_no_visto_no_vale_para_la_vida_diaria():
    p = CO.prompt_lector_bucle(EP)
    assert "NO marques lo que cualquier adulto sabe por su vida diaria: que una compañía no da la baja" in p


def test_depende_de_algo_no_visto_si_vale_para_nombres_de_la_serie_sin_explicar():
    p = CO.prompt_lector_bucle(EP)
    assert "un nombre propio de la serie que nadie explica" in p and "algo que pasó antes, fuera de plano o en otro vídeo" in p


def test_el_control_de_audio_acepta_el_giro_del_bucle():
    """No puede bloquear un capítulo de bucle por no tener escena «remate» (pasó con la hipnosis, 707)."""
    import control_audio as CA
    assert CA.tiene_giro([{"e": "gancho"}, {"e": "gag"}, {"e": "gag", "giro": True}, {"e": "moraleja"}, {"e": "absurdo"}])
    assert CA.tiene_giro([{"e": "gancho"}, {"e": "remate"}])
    assert CA.tiene_giro([{"estilo": "remate"}])
    assert not CA.tiene_giro([{"e": "gancho"}, {"e": "gag"}, {"e": "moraleja"}])
    assert not CA.tiene_giro([])


def test_un_guion_que_rehace_un_retirado_puede_llevar_su_titulo(tmp_path, monkeypatch):
    """«Táper» y «no quiero nada» se descartaron por «duplicado» del original que rehacían (retirado sin publicar)."""
    import json, os
    import montar_episodio as ME
    d = tmp_path / "revision" / "689_jambo_taper"
    d.mkdir(parents=True)
    (d / "guion.json").write_text(json.dumps({"titulo_fijo": "CUANDO NO DEVUELVES EL TÁPER"}), encoding="utf-8")
    monkeypatch.setattr(ME, "RAIZ", str(tmp_path))
    tit = {ME.norm("CUANDO NO DEVUELVES EL TÁPER").strip(), ME.norm("OTRO TÍTULO").strip()}
    assert ME.titulos_para({"_sustituye": "689_jambo_taper"}, tit) == {ME.norm("OTRO TÍTULO").strip()}
    assert ME.titulos_para({}, tit) == tit                                  # sin «_sustituye» no cambia nada
    assert ME.titulos_para({"_sustituye": "no_existe"}, tit) == tit         # solo vale para una carpeta real de revision/
    assert ME.titulos_para({"_sustituye": "../publicados/x"}, tit) == tit   # nunca para algo publicado


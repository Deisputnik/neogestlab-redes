#!/usr/bin/env python3
"""Trama Nene-Rosa-padre (orden del dueño 23/12/2026)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import trama_nene as T  # noqa: E402


def ep(c, hablan, escena, texto=None, **k):
    esc = [{"h": h, "t": "hola"} for h in hablan] + [{"h": "neo", "t": "dato"}, {"h": "jambo", "t": "¿Sabías que?"}]
    if texto:
        esc[escena - 1]["t"] = texto
    return {"capitulo": c, "escenas": esc, "trama": {"paso": "él le regala una naranja y el padre la aparta", "escena": escena}, **k}


class Trama(unittest.TestCase):
    def test_uno_de_cada_tres_es_de_la_trama(self):
        self.assertEqual([c for c in range(215, 230) if T.centrado(c)], [220, 223, 226, 229])
        self.assertEqual([T.protagonista(c) for c in (220, 221, 223, 226, 229)], ["jambo", None, "rosa", "jambo", "padre"])

    def test_capitulos_anteriores_y_rehechos_no_cambian(self):
        self.assertEqual(T.validar({"capitulo": 219}), [])
        self.assertEqual(T.validar({"capitulo": 220, "rehecho_de": "x"}), [])

    def test_sin_trama_se_rechaza(self):
        self.assertTrue(T.validar({"capitulo": 221, "escenas": []}))

    def test_capitulo_de_la_trama(self):
        bien = ep(220, ["jambo", "rosa", "padre", "jambo", "padre", "jambo"], 1, "Rosa, guapa, te traigo una naranja", protagonista="jambo")
        self.assertEqual(T.validar(bien), [])
        self.assertTrue(T.validar(ep(220, ["jambo", "sindy", "jambo"], 1, "Rosa, guapa", protagonista="jambo")))

    def test_el_montaje_admite_las_mismas_replicas_del_padre(self):
        self.assertEqual([T.tope_padre({"capitulo": c, "protagonista": p}) for c, p in ((220, "jambo"), (221, "jambo"), (229, "padre"))], [3, 2, 4])

    def test_el_nene_y_rosa_salen_juntos_en_el_plano(self):
        import formato_serie as FS
        esc = [{"e": "gancho", "h": "jambo", "t": "Un regalo para Rosa", "p": ["jambo"]}, {"e": "gag", "h": "padre", "t": "Aduana", "p": ["padre"]},
               {"e": "gag", "h": "rosa", "t": "¿No traes otro, Nene?", "p": ["rosa"]}, {"e": "gag", "h": "jambo", "t": "¿Me siento al lado de Rosa?", "p": ["jambo"]},
               {"e": "gag", "h": "rosa", "t": "Papá, están vacíos", "p": ["rosa"]}]
        FS.normalizar_padre(esc)
        self.assertEqual([e["p"] for e in esc], [["jambo"], ["padre", "rosa"], ["rosa", "jambo"], ["jambo", "rosa"], ["rosa", "padre"]])
        self.assertEqual(FS.normalizar_padre(esc), [])

    def test_guino(self):
        self.assertEqual(T.validar(ep(221, ["felipe", "sindy", "felipe"], 2, "El Nene se ha peinado, que viene Rosa")), [])
        self.assertTrue(T.validar(ep(221, ["felipe", "sindy", "felipe"], 2, "Hoy hay patatas")))

    def test_el_final_no_llega_sin_orden_del_dueno(self):
        self.assertEqual([T.fase(c)["nombre"] for c in (220, 300, 340, 5000)], ["tonteo", "Rosa madura", "Rosa se enfrenta a su padre", "Rosa se enfrenta a su padre"])

    def test_por_defecto_sin_cambio_de_aspecto(self):
        self.assertEqual([T.nivel_de(e) for e in ({}, {"capitulo": 217}, {"capitulo": 300, "rehecho_de": "x"}, {"capitulo": 221}, {"aspecto_nene": 0, "capitulo": 300})], [0, 0, 0, 1, 0])

    def test_el_nene_educado_con_rosa(self):
        malo = {"capitulo": 221, "escenas": [{"h": "jambo", "t": "Joder, Rosa"}, {"h": "jambo", "t": "Rosa, hostia"}]}
        self.assertTrue(T.validar_trato(malo))
        self.assertEqual(T.validar_trato({**malo, "capitulo": 220}), [])

    def test_el_padre_se_mete_en_medio(self):
        esc = [{"h": h, "t": "hola"} for h in ("jambo", "rosa", "felipe", "sindy", "padre")]
        self.assertTrue(T.validar_trato({"capitulo": 221, "escenas": esc, "trama": {"escena": 1}}))
        self.assertEqual(T.validar_trato({"capitulo": 221, "escenas": esc, "trama": {"escena": 3}}), [])

    def test_aspecto_solo_mejora(self):
        n = [T.nivel(c) for c in range(200, 400)]
        self.assertEqual((n[0], n[-1]), (0, 5))
        self.assertEqual(n, sorted(n))
        self.assertTrue(all(b - a <= 1 for a, b in zip(n, n[1:])))


if __name__ == "__main__":
    unittest.main()

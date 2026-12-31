#!/usr/bin/env python3
"""Pruebas de la guardia de regresión de calidad (guardia_calidad.py). Sin red, sin API.
Incluye la comprobación REAL sobre los episodios publicados del repo: si un cambio de estándar o de comprobaciones habría bloqueado un
episodio que ya salió bien con nota ≥ 90, esta prueba falla en el PR (pruebas.yml, y guardia_calidad.yml al tocar calidad_api.py,
estandar_calidad.md, version_guion.py o autocritica_gemini.py).
Ejecutar:  python3 -m unittest discover -s herramientas -p 'test_guardia_calidad.py' -v"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import guardia_calidad as G
import guionista_gemini as gg
import version_guion as vg


def _muestra_antigua():
    """Un episodio publicado con guion ANTIGUO. 04/12/2026: la prueba cogía «el más reciente» y dejó de valer cuando el más reciente pasó a ser v7
    (565). Si ya no queda ninguno antiguo en publicados/, se fabrica quitando los campos v7 al más reciente y fechándolo antes del corte."""
    ms = G.muestras(n=40)
    for m in ms:
        if not vg.es_v7(m["guion"]):
            return m
    m = dict(next((x for x in ms if not vg.es_sketch(x["guion"])), ms[0]))   # 20/12/2026: un sketch no sirve de muestra antigua (tiene su propio bloque)
    m["guion"] = {k: v for k, v in m["guion"].items() if k not in vg.V7_CLAVES and k != "generado"}
    m["guion"]["_generado"] = "2026-11-29T10:00:00Z"
    return m


def _guion(palabras, v7):
    """Guion mínimo válido (gancho + 6 golpes + remate + cierre) con `palabras` de voz en total, v7 o antiguo según la fecha de generación."""
    esc = [{"e": "gancho", "h": "rosa", "t": "a"}] + [{"e": "gag", "h": "jambo", "t": "a"} for _ in range(6)] + [{"e": "remate", "h": "neo", "t": "a"}]
    esc.append({"e": "cierre", "h": "neo", "t": " ".join(["a"] * (palabras - len(esc)))})
    return {"titulo_fijo": "CUANDO TU CUÑADO ARREGLA LA LAVADORA", "escenas": esc, "_generado": "2026-12-02T10:00:00Z" if v7 else "2026-11-29T10:00:00Z"}


class TopePalabras(unittest.TestCase):
    """El tope de 112 palabras es de la biblia v7: un guion antiguo ya publicado se mide con el tope con el que se escribió (170)."""

    def test_antiguo_de_121_palabras_no_es_regresion(self):
        g = _guion(121, v7=False)
        self.assertFalse(vg.es_v7(g))
        self.assertEqual(G._limites_guion(g), [])

    def test_antiguo_por_encima_de_su_tope_si_falla(self):
        self.assertTrue(any("palabras de voz" in x for x in G._limites_guion(_guion(G.MAX_PALABRAS_VOZ_ANTIGUO + 1, v7=False))))

    def test_v7_de_117_palabras_sigue_fallando(self):
        g = _guion(117, v7=True)
        self.assertTrue(vg.es_v7(g))
        self.assertTrue(any("117 palabras de voz" in x for x in G._limites_guion(g)))

    def test_v7_en_el_tope_pasa(self):
        self.assertEqual(G._limites_guion(_guion(gg.MAX_PALABRAS_VOZ, v7=True)), [])

    def test_muy_corto_falla_en_los_dos(self):
        for v7 in (True, False):
            self.assertTrue(any("palabras de voz" in x for x in G._limites_guion(_guion(gg.MIN_PALABRAS_VOZ - 1, v7=v7))))


class GolpesHistoria(unittest.TestCase):
    """El formato HISTORIA se mide con los límites de historia.py, no con los del formato antiguo."""

    def _golpes(self, n, historia):
        g = _guion(90, v7=True)
        g["escenas"] = [g["escenas"][0]] + [{"e": "gag", "h": "jambo", "t": "a"} for _ in range(n)] + g["escenas"][-2:]
        if historia:
            g["_historia"] = True
        return [x for x in G._limites_guion(g) if "golpes" in x]

    def test_once_golpes_valen_en_historia(self):
        self.assertEqual(self._golpes(11, historia=True), [])

    def test_fuera_de_historia_o_de_su_tope_siguen_fallando(self):
        self.assertTrue(self._golpes(11, historia=False))
        self.assertTrue(self._golpes(12, historia=True))


class Real(unittest.TestCase):
    def test_los_episodios_publicados_con_nota_90_no_se_habrian_bloqueado(self):
        ms, por_pieza, estandar = G.ejecutar()
        self.assertGreaterEqual(len(ms), 2, "faltan episodios publicados con nota ≥ 90 para comparar")
        for pid, fallos in por_pieza.items():
            self.assertEqual(fallos, [], f"{pid}: el estándar o las comprobaciones actuales lo habrían bloqueado")
        self.assertEqual(estandar, [])

    def test_sabotaje_corte_v7_adelantado_se_detecta(self):
        """Si alguien adelanta el corte v7 y las piezas antiguas pasan a «v7», la guardia lo ve."""
        # 04/12/2026: antes miraba «los últimos publicados» y dejó de valer cuando todos pasaron a ser v7 (564, 565, 567): se usa una
        # muestra antigua (real o fabricada), igual que en test_sabotaje_politica_que_rechaza_antiguos_se_detecta.
        m = _muestra_antigua()
        self.assertEqual(G.comprobar(m), [], "la muestra antigua debe pasar con el corte real")
        with mock.patch.object(vg, "V7_CORTE", "2026-11-01T00:00:00Z"):
            self.assertTrue(G.comprobar(m))

    def test_sabotaje_limite_de_palabras_se_detecta(self):
        """Bajar el tope de palabras del Guionista bloquea los guiones v7 publicados (los antiguos se miden con su tope de entonces)."""
        with mock.patch.object(gg, "MAX_PALABRAS_VOZ", 70):
            ms, por_pieza, _ = G.ejecutar(n=40)
        v7 = [m["pid"] for m in ms if vg.es_v7(m["guion"]) and not m["guion"].get("_guion_v11")]   # 21/12/2026: los v11 se miden con sketch_v11, no con MAX_PALABRAS_VOZ
        self.assertTrue(v7, "no hay ningún episodio v7 publicado con nota ≥ 90 para comprobar el tope de palabras")
        self.assertTrue(all(any("palabras de voz" in x for x in por_pieza[p]) for p in v7))

    def test_sabotaje_politica_que_rechaza_antiguos_se_detecta(self):
        original = vg.politica_version

        def mala(datos, guion, faltas, intentos):
            return "ok", dict(datos), ""   # el rechazo V1-V7 de una pieza antigua ya no se reintenta
        with mock.patch.object(vg, "politica_version", mala):
            m = _muestra_antigua()
            f = G.comprobar(m)
        self.assertTrue(any("ya no se reintenta" in x for x in f))
        self.assertIs(vg.politica_version, original)


class Estandar(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def escribir(self, texto):
        ruta = os.path.join(self.d, "estandar.md")
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        return ruta

    def test_el_estandar_real_cumple(self):
        self.assertEqual(G.comprobar_estandar(), [])

    def test_estandar_sin_ambito_ni_nota_minima(self):
        f = G.comprobar_estandar(self.escribir("# Estándar\n\nVersión 12 (nuevo).\nBloqueos V1-V7 para todos."))
        self.assertTrue(any("nota mínima" in x for x in f))
        self.assertTrue(any("ámbito" in x for x in f))

    def test_estandar_ausente(self):
        self.assertTrue(G.comprobar_estandar(os.path.join(self.d, "no_existe.md")))


class Muestras(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)

    def pieza(self, pid, nota=91, aprobado=True, con_eps=True, extra_cal=None, tipo="reel", guion=True):
        d = os.path.join(self.d, pid)
        os.makedirs(d)
        cal = {"aprobado": aprobado, "nota": nota}
        cal.update(extra_cal or {})
        for nombre, obj in (("calidad.json", cal), ("post.json", {"tipo": tipo})) + ((("guion.json", {"escenas": []}),) if guion else ()):
            with open(os.path.join(d, nombre), "w", encoding="utf-8") as f:
                json.dump(obj, f)
        if con_eps:
            with open(os.path.join(d, "eps.json"), "w", encoding="utf-8") as f:
                json.dump([{}], f)

    def test_elige_los_mas_recientes_aprobados_con_nota_90_y_prefiere_los_que_tienen_eps(self):
        self.pieza("540_jambo_a", con_eps=False)
        self.pieza("541_jambo_b")
        self.pieza("542_jambo_c")
        self.pieza("543_jambo_nota_baja", nota=89)
        self.pieza("544_jambo_rechazada", aprobado=False, nota=95)
        self.pieza("545_jambo_dueno", extra_cal={"aprobado_por": "dueño"})
        self.pieza("546_promo_app")
        self.pieza("547_jambo_recorte", tipo="recorte")
        self.pieza("548_jambo_sin_guion", guion=False)
        self.assertEqual([m["pid"] for m in G.muestras(self.d, 3)], ["542_jambo_c", "541_jambo_b", "540_jambo_a"])
        self.assertEqual([m["pid"] for m in G.muestras(self.d, 2)], ["542_jambo_c", "541_jambo_b"])

    def test_sin_muestras_suficientes_el_main_falla(self):
        self.pieza("540_jambo_a")
        self.assertEqual(G.main(["--publicados", self.d]), 1)


if __name__ == "__main__":
    unittest.main()

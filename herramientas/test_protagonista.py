#!/usr/bin/env python3
"""Pruebas de herramientas/protagonista.py (14/12/2026): protagonista rotatorio, todos en escena y continuidad."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import protagonista as PR


def esc(h, t, e="gag", **k):
    return {"h": h, "t": t, "e": e, **k}


def guion(cap=644):
    """Capítulo con Felipe de protagonista (644 % 6 == 2): lo cumple todo."""
    escenas = [
        esc("sindy", "¡Doscientos euros del regalo de la comunidad! ¿Quién paga?", "gancho"),
        esc("felipe", "Yo pago, claro, sí, sí. ¿Pero qué regalo era?"),
        esc("rosa", "Felipe, la cuenta del regalo no sale, faltan cuarenta euros."),
        esc("padre", "Eso es del corasón, hijo. A mí la cinta de correr me costó más."),
        esc("jambo", "¡Qué pasa, loco! Felipe, yo te cobro el regalo y tú me das algo, por mis hijos."),
        esc("conchaqueton", "Felipe, el recibo lo dejé para la semana que viene, como Ramón manda."),
        esc("felipe", "Vale, sí, pago el regalo, la cinta de correr y lo que sea.", giro=True, risa=True),
        esc("sindy", "Felipe, dijiste que sí sin leer el regalo. Otra vez."),
        esc("felipe", "Mi novia me grita por teléfono: ¡el regalo era mío!"),
        esc("neo", "Dato: el regalo de la comunidad lo pagó Felipe tres veces.", "remate"),
    ]
    return {"capitulo": cap, "_guion_v10": True, "protagonista": "felipe",
            "lio_del_protagonista": "A Felipe le han endosado pagar el regalo de la comunidad por no saber decir que no a nadie.",
            "aporta": {"rosa": "la cuenta del regalo que no sale", "sindy": "destapa que dijo sí sin leer", "jambo": "el negocio que saca del regalo",
                       "padre": "su diagnóstico del corasón y su cinta de correr", "conchaqueton": "el recibo que dejó para la semana que viene",
                       "neo": "el dato final del regalo pagado tres veces"},
            "continuidad": "Sigue el regalo de la comunidad que quedó colgado en el capítulo anterior con la cuenta.",
            "avance_siguiente": "Sindy descubre quién escondió el dinero del regalo de la comunidad."}, escenas


class Protagonista(unittest.TestCase):
    def test_rotacion_reparte_a_los_seis_y_es_estable(self):
        seis = [PR.protagonista(c) for c in range(643, 649)]
        self.assertEqual(sorted(seis), sorted(PR.ROTACION))
        self.assertEqual(PR.protagonista(644), PR.protagonista(644 + 6))
        self.assertEqual(PR.siguiente(643), PR.protagonista(644))
        self.assertIsNone(PR.protagonista(None))
        self.assertIsNone(PR.protagonista(True))

    def test_bloque_de_prompt_lista_cada_capitulo(self):
        b = PR.bloque_prompt(643, 3)
        for c in (643, 644, 645):
            self.assertIn(f"capítulo {c}: PROTAGONISTA", b)
        self.assertIn("avance_siguiente", b)

    def test_guion_correcto_pasa(self):
        ep, escenas = guion()
        self.assertEqual(PR.comprobar(ep, escenas), [])

    def test_solo_aplica_a_guiones_v10(self):
        ep, escenas = guion()
        ep.pop("_guion_v10")
        ep["protagonista"] = "rosa"
        self.assertEqual(PR.comprobar(ep, escenas), [])

    def test_protagonista_equivocado(self):
        ep, escenas = guion()
        ep["protagonista"] = "rosa"
        self.assertTrue(any("le toca Felipe" in m for m in PR.comprobar(ep, escenas)))

    def test_tienen_que_salir_todos(self):
        ep, escenas = guion()
        escenas = [e for e in escenas if e["h"] != "conchaqueton"]
        self.assertTrue(any("faltan: Concha" in m for m in PR.comprobar(ep, escenas)))

    def test_protagonista_habla_poco_o_menos_que_otro(self):
        ep, escenas = guion()
        escenas[-2]["h"] = "sindy"   # Felipe se queda con 2 réplicas
        ms = PR.comprobar(ep, escenas)
        self.assertTrue(any("tiene 2 réplicas" in m for m in ms))

    def test_giro_ajeno_al_protagonista(self):
        ep, escenas = guion()
        for e in escenas:
            e.pop("giro", None)
        escenas[2]["giro"] = True   # lo dice Rosa y no nombra a Felipe
        escenas[2]["t"] = "La cuenta del regalo no sale, faltan cuarenta euros."
        self.assertTrue(any("el giro lo dice" in m for m in PR.comprobar(ep, escenas)))

    def test_falta_lio_aporta_y_continuidad(self):
        ep, escenas = guion()
        for k in ("lio_del_protagonista", "aporta", "continuidad"):
            malo = copy.deepcopy(ep)
            malo.pop(k)
            self.assertTrue(PR.comprobar(malo, escenas), k)
        malo = copy.deepcopy(ep)
        malo["aporta"].pop("padre")
        self.assertTrue(any("aporta.padre" in m for m in PR.comprobar(malo, escenas)))

    def test_la_continuidad_tiene_que_oirse_en_las_primeras_replicas(self):
        ep, escenas = guion()
        ep["continuidad"] = "Retoma la goma de borrar que Jambo vendió a Rosa el martes pasado en el portal."
        self.assertTrue(any("CONTINUIDAD" in m for m in PR.comprobar(ep, escenas)))

    def test_el_avance_deja_colgado_al_siguiente_protagonista(self):
        ep, escenas = guion()
        ep["avance_siguiente"] = "Alguien descubre quién escondió el dinero del regalo de la comunidad."
        self.assertTrue(any("tiene que dejar colgado a Sindy" in m for m in PR.comprobar(ep, escenas)))

    def test_capricho_del_padre_cuando_protagoniza(self):
        ep, escenas = guion(645 + 0)   # 645 % 6 == 3 → sindy; buscamos el del padre
        cap = next(c for c in range(640, 660) if PR.protagonista(c) == "padre")
        ep, escenas = guion(cap)
        ep["protagonista"] = "padre"
        for e in escenas:
            if e["h"] == "felipe":
                e["h"] = "padre"
        ep["avance_siguiente"] = "Concha deja el plazo del regalo para la semana que viene."
        self.assertTrue(any("capricho_padre" in m for m in PR.comprobar(ep, escenas)))
        ep["capricho_padre"] = "Se compró una cinta de correr y la usó tres días."
        self.assertEqual([m for m in PR.comprobar(ep, escenas) if "capricho" in m.lower()], [])

    def test_apagado_no_comprueba_nada(self):
        ep, escenas = guion()
        ep["protagonista"] = "rosa"
        PR.PROTAGONISTA_ACTIVO = False
        try:
            self.assertEqual(PR.comprobar(ep, escenas), [])
            self.assertIsNone(PR.protagonista(644))
        finally:
            PR.PROTAGONISTA_ACTIVO = True


if __name__ == "__main__":
    unittest.main()

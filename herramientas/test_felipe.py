#!/usr/bin/env python3
"""Protege la personalidad de Felipe (órdenes del dueño 13/12 y 19/12/2026): dibujo, encargo del guionista y validador."""
import os
import unittest

import guionista_claude as GC

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ep(lineas, prota="rosa", cap=300):
    return {"protagonista": prota, "capitulo": cap, "escenas": [{"h": h, "t": t} for h, t in lineas]}


class Felipe(unittest.TestCase):
    def test_dibujo_con_barba_bermudas_y_despeinado(self):
        js = open(os.path.join(RAIZ, "render", "estudio", "src", "studio", "characters.js"), encoding="utf-8").read()
        ficha = next(l for l in js.splitlines() if l.startswith("  felipe: {"))
        for rasgo in ("barba:", "bermudas: true", "despeinado: true"):
            self.assertIn(rasgo, ficha)
        for uso in ("barbaPoblada(ctx", "c.bermudas", "pelosRevueltos(ctx"):
            self.assertIn(uso, js)

    def test_gag_rota_en_sus_capitulos_de_protagonista(self):
        self.assertEqual({GC.gag_felipe(c) for c in range(1, 60, 5)}, set(range(len(GC.GAGS_FELIPE))))

    def test_encargo_lleva_su_seccion(self):
        self.assertIn("gag principal de Felipe", GC.bloque_felipe(300, 1))
        self.assertIn("{bloque_felipe(cap0, n)}", open(GC.__file__, encoding="utf-8").read())

    def test_felipe_sin_rasgos_se_rechaza(self):
        self.assertTrue(GC.validar_felipe(ep([("felipe", "El recibo ha subido mucho.")])))
        self.assertEqual(GC.validar_felipe(ep([("felipe", "Lo vi en Tok Tok.")])), [])
        self.assertEqual(GC.validar_felipe(ep([("rosa", "Hola.")])), [])

    def test_protagonista_cumple_su_gag(self):
        cap = next(c for c in range(1, 50) if GC.gag_felipe(c) == 2)
        self.assertTrue(GC.validar_felipe(ep([("felipe", "Lo vi en Tok Tok.")], "felipe", cap)))
        self.assertEqual(GC.validar_felipe(ep([("felipe", "Lo saqué del contenedor.")], "felipe", cap)), [])

    def test_una_sola_coletilla(self):
        self.assertTrue(GC.validar_felipe(ep([("felipe", "Lo vi en Tok Tok."), ("felipe", "Te pido disculpas.")])))


if __name__ == "__main__":
    unittest.main()

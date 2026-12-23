#!/usr/bin/env python3
"""Pie de Instagram sin URL (experimento de monetización 06–12/12/2026, §0.9): la URL de /solicitar no es clicable en el pie,
así que a Instagram se envía «Enlace en el perfil.»; post["texto"] no cambia (YouTube y Facebook sacan de él su enlace)."""
import glob
import json
import os
import sys
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)
import publicar_gh as P

URL = "https://centro-de-contenido-apps-2f0a3cd6.base44.app/solicitar?app=gestion-integral-7d&src=instagram"
CIERRE = "Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso"


class PieInstagram(unittest.TestCase):
    def test_quita_la_url_y_deja_enlace_en_el_perfil(self):
        t = f"Cuando llega el SMS\n#humor\n{CIERRE} → {URL}\nVoz generada por IA."
        r = P.pie_instagram(t)
        self.assertNotIn("http", r)
        self.assertNotIn("→", r)
        self.assertIn(f"{CIERRE}. Enlace en el perfil.\nVoz generada por IA.", r)

    def test_url_en_linea_propia(self):
        r = P.pie_instagram(f"{CIERRE}.\n{URL}\n#pymes")
        self.assertEqual(r, f"{CIERRE}.\nEnlace en el perfil.\n#pymes")

    def test_no_duplica_si_ya_lo_dice(self):
        r = P.pie_instagram(f"Pruébala gratis: 2 facturas al mes, sin permanencia. Enlace en el perfil.\n{URL}")
        self.assertEqual(r.lower().count("enlace en el perfil"), 1)
        self.assertNotIn("http", r)

    def test_sin_url_no_toca_nada(self):
        t = "Episodio sin producto.\n#humor\n\nVoz generada por IA."
        self.assertEqual(P.pie_instagram(t), t)
        self.assertEqual(P.pie_instagram(""), "")
        self.assertEqual(P.pie_instagram(None), "")

    def test_no_toca_otras_urls(self):
        t = "Mira el ejemplo: https://ajreparacion.com"
        self.assertEqual(P.pie_instagram(t), t)

    def test_dominio_desnudo_se_cambia_por_enlace_en_el_perfil(self):
        # promos 668 y 669 del 22 y 23/12/2026: salieron con «neogestlab.com» en el pie y sin «Enlace en el perfil.»
        r = P.pie_instagram("Menos papeleo, más tiempo para lo tuyo.\nneogestlab.com\n#NeogestLab\nBy Neogest Lab")
        self.assertNotIn("neogestlab.com", r)
        self.assertEqual(r, "Menos papeleo, más tiempo para lo tuyo.\nEnlace en el perfil.\n#NeogestLab\nBy Neogest Lab")
        r = P.pie_instagram("Todo un mundo de apps. Conócelas en neogestlab.com\n#NeogestLab")
        self.assertNotIn("neogestlab.com", r)
        self.assertEqual(r.lower().count("enlace en el perfil"), 1)

    def test_dominio_desnudo_no_duplica_ni_toca_otros_dominios(self):
        r = P.pie_instagram("Enlace en el perfil.\nneogestlab.com")
        self.assertEqual(r.lower().count("enlace en el perfil"), 1)
        self.assertNotIn("neogestlab.com", r)
        t = "Escríbenos a hola@neogestlab.com o en otroneogestlab.com.es"
        self.assertEqual(P.pie_instagram(t), t)

    def test_la_cola_real_sale_sin_url_y_con_el_cierre(self):
        for ruta in glob.glob(os.path.join(RAIZ, "cola", "*", "post.json")):
            with open(ruta, encoding="utf-8") as f:
                texto = json.load(f).get("texto", "")
            r = P.pie_instagram(texto)
            self.assertNotIn("/solicitar?", r, ruta)
            if "/solicitar?" in texto:
                self.assertEqual(r.lower().count("enlace en el perfil"), 1, ruta)
            if CIERRE in texto:
                self.assertIn(CIERRE, r, ruta)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Pruebas de actualidad.py (filtrado) y aprendizaje.py (rasgos, grupos, Zernio, YouTube, cifras) y de la regla R10 del controlador.
Uso: python3 herramientas/test_aprendizaje_actualidad.py   (sin red, sin secretos)"""
import datetime as dt
import os
import sys
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import actualidad as ac  # noqa: E402
import aprendizaje as ap  # noqa: E402

UTC = dt.timezone.utc
AHORA = dt.datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def it(titulo, dias=1, resumen="", url="https://x.test/a"):
    return {"titulo": titulo, "url": url, "fecha": AHORA - dt.timedelta(days=dias), "fuente": "T", "resumen": resumen}


class TestActualidad(unittest.TestCase):
    def test_acepta_factura(self):
        r = ac.filtrar(it("La factura de la luz sube un 6,5% en noviembre"), AHORA, oficial=True)
        self.assertIsNotNone(r)
        self.assertEqual(r["ambito"], "dinero_de_casa")

    def test_descarta_politica(self):
        self.assertIsNone(ac.filtrar(it("El PSOE y el PP pactan la tarifa de la luz en el Congreso"), AHORA, True))

    def test_descarta_tragedia(self):
        self.assertIsNone(ac.filtrar(it("Muere un hombre por una explosión de gas en una vivienda"), AHORA, True))

    def test_descarta_persona_en_fuente_no_oficial(self):
        self.assertIsNone(ac.filtrar(it("Hoy la cantante Rosa Pérez anuncia su factura de la luz"), AHORA, False))
        self.assertIsNotNone(ac.filtrar(it("Hoy la factura de la luz baja un poco"), AHORA, False))

    def test_black_friday_no_es_persona(self):
        self.assertIsNotNone(ac.filtrar(it("Ofertas de Black Friday: cómo comparar precios"), AHORA, False))

    def test_fuera_de_ventana_y_futuro(self):
        self.assertIsNone(ac.filtrar(it("La factura de la luz sube", dias=9), AHORA, True))
        self.assertIsNone(ac.filtrar(it("La factura de la luz sube", dias=-3), AHORA, True))

    def test_sin_tema_util(self):
        self.assertIsNone(ac.filtrar(it("Nuevo récord de la selección de ajedrez"), AHORA, True))

    def test_sin_url_o_sin_fecha(self):
        self.assertIsNone(ac.filtrar(it("La factura de la luz sube", url=""), AHORA, True))
        x = it("La factura de la luz sube"); x["fecha"] = None
        self.assertIsNone(ac.filtrar(x, AHORA, True))

    def test_parsear_rss_y_trends(self):
        rss = ("<rss><channel><item><title><![CDATA[Suscripciones &amp; cobros - Diario]]></title><link>https://a.test/1</link>"
               "<pubDate>Mon, 30 Nov 2026 10:00:00 +0100</pubDate><source url='x'>Diario</source><description>&lt;p&gt;hola&lt;/p&gt;</description></item>"
               "<item><title>luz hoy</title><ht:news_item_title>Precio de la luz por horas</ht:news_item_title>"
               "<ht:news_item_url>https://b.test/2</ht:news_item_url><pubDate>Mon, 30 Nov 2026 07:20:00 -0800</pubDate></item></channel></rss>")
        a = ac.parsear_feed(rss, "F")
        self.assertEqual(a[0]["titulo"], "Suscripciones & cobros")
        self.assertEqual(a[0]["resumen"], "hola")
        self.assertEqual(a[1]["titulo"], "Precio de la luz por horas")
        self.assertEqual(a[1]["url"], "https://b.test/2")
        self.assertIsNotNone(a[1]["fecha"].tzinfo)

    def test_seleccion_limita_por_tema(self):
        its = [dict(it(f"Factura de la luz número {i}", url=f"https://x.test/{i}"), _oficial=True) for i in range(6)]
        its = [dict(x, titulo=f"Factura de la luz distinta {chr(97 + i) * 5}") for i, x in enumerate(its)]
        self.assertLessEqual(len(ac.seleccionar(its, AHORA)), 2)


class TestRasgos(unittest.TestCase):
    def test_rasgos_con_campos_nuevos_ausentes(self):
        g = {"ambito": "casa", "gancho_tipo": "pregunta_abierta", "set": "salon",
             "escenas": [{"h": "rosa"}, {"h": "rosa"}, {"h": "felipe"}, {"h": "neo"}, {"h": "neo"}, {"h": "neo"}]}
        r = ap.rasgos_pieza("540_jambo_x", g, {"_duracion_s": 54.4}, {"publicado": "2026-11-30T14:14:19+00:00"})
        self.assertEqual(r["protagonista"], "rosa")
        self.assertEqual(r["franja_hora"], "tarde(13-17)")     # 15:14 en Madrid
        self.assertEqual(r["franja_duracion"], "45-60s")
        self.assertIsNone(r["pregunta_existencial"])
        self.assertIsNone(r["caso_real"])
        self.assertEqual(r["tipo"], "jambo")

    def test_rasgos_con_campos_nuevos(self):
        g = {"pregunta_existencial": "¿Quién soy?", "caso_real": False, "coletillas_nuevas": {"a": "b"}, "protagonista": "Sindy"}
        r = ap.rasgos_pieza("1_jambo", g, {}, {"publicado": "2026-11-30T20:00:00+00:00"})
        self.assertIs(r["pregunta_existencial"], True)
        self.assertIs(r["caso_real"], False)
        self.assertIs(r["coletilla"], True)
        self.assertEqual(r["protagonista"], "sindy")
        self.assertEqual(r["franja_hora"], "noche(18-23)")

    def _filas(self):
        def f(v, amb, pe=None):
            return {"slug": amb + str(v), "titulo": "t", "edad_h": 24, "vph": v, "vistas": v * 24, "pct_visto": 50.0, "comentarios": 1,
                    "rasgos": {"ambito": amb, "pregunta_existencial": pe, "tipo": "jambo"}}
        return [f(10, "casa", True), f(12, "casa", True), f(2, "barrio", False), f(4, "barrio", False), f(3, "barrio", None)]

    def test_grupos_relacion_con_la_media(self):
        gs, glob_v = ap.grupos(self._filas())
        self.assertAlmostEqual(glob_v, 6.2)
        casa = next(g for g in gs if g["rasgo"] == "ambito" and g["valor"] == "casa")
        self.assertEqual(casa["n"], 2)
        self.assertAlmostEqual(casa["relacion_vph"], round(11 / 6.2, 2))
        self.assertIn("muy poco fiable", casa["fiabilidad"])
        self.assertFalse(any(g["rasgo"] == "tipo" for g in gs))   # un solo valor: no compara
        pe = [g for g in gs if g["rasgo"] == "pregunta_existencial"]
        self.assertEqual({g["valor"] for g in pe}, {"True", "False"})   # None se ignora

    def test_vph_ignora_piezas_recientes(self):
        self.assertIsNone(ap.vph({"vistas": 100}, 2))
        self.assertEqual(ap.vph({"vistas": 120}, 12), 10)
        self.assertIsNone(ap.vph({"vistas": None}, 12))

    def test_cifras_inventadas(self):
        base = '{"vph": 1.88, "n": 8}'
        self.assertEqual(ap.cifras_inventadas("Rosa rinde 1.88 vistas/h con N=8; 5 recomendaciones", base), [])
        self.assertEqual(ap.cifras_inventadas("Rosa sube un 45 %", base), ["45"])

    def test_recomendaciones_sin_datos(self):
        self.assertEqual(ap.recomendaciones_estadisticas({"instagram": {"n": 0}}), [])


class TestFuentes(unittest.TestCase):
    def setUp(self):
        self.orig = ap.http_json
        self.env = dict(os.environ)

    def tearDown(self):
        ap.http_json = self.orig
        os.environ.clear()
        os.environ.update(self.env)

    def pieza(self):
        return {"slug": "540_jambo_x", "publicado": "2026-11-29T10:00:00+00:00", "primera_linea": "Cuando te cambian la clave del wifi",
                "ids": {"youtube": "VID1"}, "rasgos": {"duracion_s": 22.2}, "metricas": {}}

    def test_zernio_une_por_texto(self):
        os.environ["ZERNIO_API_KEY"] = "k"
        post = {"_id": "z1", "content": "Cuando te cambian la clave del wifi Mándaselo a ese...",
                "analytics": {"views": 48, "likes": 4, "comments": 0, "shares": 1, "saves": 2, "igReelsAvgWatchTime": 6180,
                              "completionRate": 0.12, "videoDurationSeconds": 22.2, "retentionCurve": {"0": 1}}}
        ap.http_json = lambda *a, **k: {"posts": [post], "pagination": {"pages": 1}}
        pz, fu = self.pieza(), {}
        ap.metricas_zernio([pz], fu)
        m = pz["metricas"]["tiktok"]
        self.assertEqual((m["vistas"], m["me_gusta"], m["guardados"], m["ver_medio_s"], m["pct_visto"]), (48, 4, 2, 6.18, 12.0))
        self.assertIn("1 de 1", fu["tiktok"])

    def test_zernio_sin_clave_degrada(self):
        os.environ.pop("ZERNIO_API_KEY", None)
        fu = {}
        ap.metricas_zernio([self.pieza()], fu)
        self.assertIn("falta ZERNIO_API_KEY", fu["tiktok"])

    def test_youtube_sin_alcance_analytics(self):
        os.environ.update(YOUTUBE_API_KEY="k", YOUTUBE_CLIENT_ID="i", YOUTUBE_CLIENT_SECRET="s", YOUTUBE_REFRESH_TOKEN="r")

        def falso(url, *a, **k):
            if "oauth2.googleapis.com/token" in url:
                return {"access_token": "t", "scope": "https://www.googleapis.com/auth/youtube"}
            if "youtube/v3/videos" in url:
                return {"items": [{"id": "VID1", "statistics": {"viewCount": "100", "likeCount": "5", "commentCount": "2"},
                                   "contentDetails": {"duration": "PT22S"}}]}
            raise AssertionError("no debe llamar a Analytics sin el alcance: " + url)
        ap.http_json = falso
        pz, fu = self.pieza(), {}
        ap.metricas_youtube([pz], fu)
        self.assertEqual(pz["metricas"]["youtube"]["vistas"], 100)
        self.assertEqual(pz["metricas"]["youtube"]["duracion_s"], 22)
        self.assertIn("FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly", fu["youtube_analytics"])

    def test_youtube_con_alcance_analytics(self):
        os.environ.update(YOUTUBE_API_KEY="k", YOUTUBE_CLIENT_ID="i", YOUTUBE_CLIENT_SECRET="s", YOUTUBE_REFRESH_TOKEN="r")

        def falso(url, *a, **k):
            if "oauth2.googleapis.com/token" in url:
                return {"access_token": "t", "scope": "https://www.googleapis.com/auth/youtube " + ap.SCOPE_ANALYTICS}
            if "youtube/v3/videos" in url:
                return {"items": [{"id": "VID1", "statistics": {"viewCount": "100"}, "contentDetails": {"duration": "PT22S"}}]}
            return {"columnHeaders": [{"name": "video"}, {"name": "views"}, {"name": "averageViewDuration"}, {"name": "averageViewPercentage"}],
                    "rows": [["VID1", 100, 11.0, 50.0]]}
        ap.http_json = falso
        pz, fu = self.pieza(), {}
        ap.metricas_youtube([pz], fu)
        self.assertEqual(pz["metricas"]["youtube"]["pct_visto"], 50.0)
        self.assertEqual(pz["metricas"]["youtube"]["ver_medio_s"], 11.0)
        self.assertIn("ok", fu["youtube_analytics"])


class TestControlador(unittest.TestCase):
    def test_r10_hora(self):
        import controlador as c
        self.assertFalse(c.toca_aprendizaje(dt.datetime(2026, 11, 30, 6, 29, tzinfo=UTC)))
        self.assertTrue(c.toca_aprendizaje(dt.datetime(2026, 11, 30, 6, 30, tzinfo=UTC)))
        self.assertTrue(c.toca_aprendizaje(dt.datetime(2026, 11, 30, 23, 0, tzinfo=UTC)))
        self.assertEqual(c.COOLDOWN_APRENDIZAJE_MIN, 1200)


if __name__ == "__main__":
    unittest.main(verbosity=1)

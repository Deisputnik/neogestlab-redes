import datetime as dt
import json
import os
import tempfile
import unittest

import retirada_frase as F

AHORA = dt.datetime(2027, 1, 5, 12, 0, tzinfo=dt.timezone.utc)
CFG = {"activo": True, "borrar_desde": "2026-12-23", "verificar_horas": 6}


def res(sufijo, publicado="2027-01-04T10:00:00+00:00", **extra):
    base = {"media_id": "ig" + sufijo, "publicado": publicado,
            "youtube": {"estado": "publicado", "video_id": "yt" + sufijo}, "facebook": {"estado": "publicado", "video_id": "fb" + sufijo}}
    base.update(extra)
    return base


class BorradoConSustituto(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.pub, self.cola = os.path.join(d.name, "publicados"), os.path.join(d.name, "cola")
        os.makedirs(self.cola)
        previo = F.PUBLICADOS, F.COLA
        F.PUBLICADOS, F.COLA = self.pub, self.cola
        self.addCleanup(lambda: (setattr(F, "PUBLICADOS", previo[0]), setattr(F, "COLA", previo[1])))
        self.borrados = []

    def pieza(self, nombre, r):
        os.makedirs(os.path.join(self.pub, nombre))
        with open(os.path.join(self.pub, nombre, "resultado.json"), "w") as f:
            json.dump(r, f)

    def borrar(self, datos, verificar=lambda red, i: True, cfg=CFG, ahora=AHORA):
        return F.borrar_antiguos(datos, cfg, verificar, lambda red, i: self.borrados.append((red, i)), ahora=ahora)

    def datos(self, estado="publicado"):
        return {"videos": [{"pieza": "a", "metodo": "tarjeta", "estado": estado, "sustituto": "b"}]}

    def test_sin_sustituto_publicado_no_borra(self):
        self.pieza("a", res("1"))
        os.makedirs(os.path.join(self.cola, "b"))
        self.assertEqual(self.borrar(self.datos("en_cola")), [])
        self.assertEqual(self.borrar(self.datos("publicado")), [])   # estado mentiroso: sin resultado.json tampoco
        self.assertEqual(self.borrados, [])

    def test_borra_solo_las_redes_publicadas_y_comprobadas(self):
        self.pieza("a", res("1"))
        self.pieza("b", res("2", facebook={"estado": "error"}))
        datos = self.datos("en_cola")
        filas = self.borrar(datos, verificar=lambda red, i: red != "youtube")
        self.assertEqual(self.borrados, [("instagram", "ig1")])
        self.assertEqual((filas[0]["id"], filas[0]["sustituto"]), ("ig1", "ig2"))
        self.assertEqual(datos["videos"][0]["estado"], "publicado")
        self.borrar(datos)   # después pasa la comprobación de YouTube; Facebook sigue sin sustituto
        self.assertEqual(self.borrados, [("instagram", "ig1"), ("youtube", "yt1")])
        self.assertNotIn("facebook", datos["videos"][0]["borrados"])

    def test_completado_y_frenos(self):
        self.pieza("a", res("1"))
        self.pieza("b", res("2"))
        self.assertEqual(self.borrar(self.datos(), cfg=dict(CFG, borrar_desde="2027-02-01")), [])
        self.assertEqual(self.borrar(self.datos(), cfg=dict(CFG, activo=False)), [])
        self.assertEqual(self.borrar(self.datos(), ahora=dt.datetime(2027, 1, 4, 11, tzinfo=dt.timezone.utc)), [])   # recién publicado
        datos = self.datos()
        self.assertEqual(len(self.borrar(datos)), 3)
        self.assertEqual(datos["videos"][0]["estado"], "completado")

    def test_error_al_comprobar_no_borra(self):
        self.pieza("a", res("1"))
        self.pieza("b", res("2"))

        def falla(red, i):
            raise RuntimeError("sin red")
        self.assertEqual(self.borrar(self.datos(), verificar=falla), [])
        self.assertEqual(self.borrados, [])

    def test_sustituto_perdido_vuelve_a_pendiente(self):
        v = F.reconciliar(self.datos("en_cola"))["videos"][0]
        self.assertEqual((v["estado"], v["intentos"], "sustituto" in v), ("pendiente", 1, False))


class Textos(unittest.TestCase):
    FRASE = "Gato. Pide tu prueba gratuita: https://x.app/solicitar?src=youtube"

    def test_youtube_respeta_el_tope_y_conserva_categoria(self):
        videos = {i: {"title": "T", "description": self.FRASE, "categoryId": "28"} for i in "abc"}
        videos["z"] = {"title": "T", "description": "limpio", "categoryId": "28"}
        escritos, hechos = {}, {}
        n = F.tanda_youtube(["z", "no", "a", "b", "c"], hechos, 2, videos.get, lambda i, s: escritos.__setitem__(i, s))
        self.assertEqual((n, sorted(escritos)), (2, ["a", "b"]))
        self.assertEqual(escritos["a"]["categoryId"], "28")
        self.assertNotIn("gratuita", escritos["a"]["description"])
        self.assertEqual((hechos["z"], hechos["no"], "c" in hechos), ("sin_frase", "no_existe", False))

    def test_facebook_texto_y_comentario_propio(self):
        escritos, hechos = [], {}
        F.tanda_facebook(["1", "p_2"], hechos, 5, lambda i, c: self.FRASE if i == "1" else "limpio",
                         lambda i, c, t: escritos.append((i, c)), lambda i: [("9_1", self.FRASE)] if i == "p_2" else [])
        self.assertEqual(escritos, [("1", "description"), ("9_1", "message")])
        self.assertEqual((hechos["1"], hechos["p_2"]), ("corregido", "corregido"))


class Videos(unittest.TestCase):
    def test_spec_sin_frase(self):
        spec = {"scenes": [{"voice": {"text": "Pide tu prueba gratuita, sin tarjeta y sin compromiso. Enlace en el perfil."},
                            "texts": [{"text": "App"}, {"text": "Pide tu prueba gratuita · sin tarjeta"}, {"text": "By Neogest Lab"}]},
                           {"voice": {"text": "Hola"}, "texts": []}]}
        nuevo, n = F.spec_sin_frase(spec)
        self.assertEqual(n, 1)
        self.assertEqual(nuevo["scenes"][0]["voice"]["text"], F.CIERRE + " Enlace en el perfil.")
        self.assertEqual([t["text"] for t in nuevo["scenes"][0]["texts"]], ["App", F.CIERRE])

    def test_sustituto_usa_el_nombre_vigente(self):
        post = {"app": "GPS Andaluz", "app_slug": "gps-andaluz", "texto": "GPS Andaluz estrena. #gpsandaluz",
                "youtube": {"titulo": "GPS Andaluz"}}
        nuevo = F.post_sustituto(post, "816_gps_andaluz_x", {"instagram": "1", "youtube": "2"})
        self.assertEqual(nuevo["texto"], "Copiloto Pro GPS estrena. #copilotoprogps")
        self.assertEqual(nuevo["app_slug"], "gps-andaluz")
        self.assertEqual(nuevo["sustituye"], "816_gps_andaluz_x")
        self.assertTrue(nuevo["youtube"]["omitir"])
        spec = {"scenes": [{"texts": [{"text": "GPS Andaluz"}], "voice": {"text": "Con GPS Libre"},
                            "background": {"url": "https://x/gps_v2_compartir.mp4"}}]}
        texto = json.dumps(F.nombre_vigente(spec), ensure_ascii=False)
        self.assertNotIn("GPS Andaluz", texto)
        self.assertNotIn("GPS Libre", texto)
        self.assertIn("gps_v2_compartir_cpg.mp4", texto)

    def test_inicio_frase(self):
        pal = [(w, float(i), i + 1.0) for i, w in enumerate("Felipe acepta una prueba gratis y paga . Pide tu prueba gratuita".split())]
        self.assertEqual(F.inicio_frase(pal, 12.0), 8.0)
        self.assertIsNone(F.inicio_frase(pal[:7], 7.0))

    def test_post_sustituto_y_herencia(self):
        post = {"texto": "A\nPide tu prueba gratuita. Enlace en el perfil.", "video_externo": "u", "tiktok": {"video_corto": "u"}}
        nuevo = F.post_sustituto(post, "600_x", {"instagram": "1", "facebook": "2"})
        self.assertNotIn("video_externo", nuevo)
        self.assertEqual((nuevo["youtube"].get("omitir"), nuevo["facebook"].get("omitir"), nuevo["tiktok"]["omitir"]), (True, None, True))
        self.assertIsNone(F.heredar_calidad({"aprobado": True, "nota": 89}, "a", "x"))
        self.assertEqual(F.heredar_calidad({"aprobado": True, "nota": 93}, "a", "x")["nota"], 93)


if __name__ == "__main__":
    unittest.main()

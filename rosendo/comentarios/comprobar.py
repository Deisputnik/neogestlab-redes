"""Pruebas locales con YouTube y Gemini simulados. No se llama test_*.py a propósito: rosendo.yml pasa pytest a toda la
carpeta antes de subir vídeos y un fallo aquí no debe frenar la publicación. Uso: python3 rosendo/comentarios/comprobar.py"""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import comentar as c  # noqa: E402

AHORA = dt.datetime(2026, 12, 29, 19, 0, tzinfo=dt.timezone.utc)
CFG = {"tope_dia": 99, "separacion_min": 0, "antiguedad_max_horas": 6}
CUENTAS = [{"cuenta": f"@c{i}", "id": f"UC{i:022d}", "nombre": f"C{i}", "tipo": "humor"} for i in range(8)]
BUENO = "Diógenes vivía en una tinaja y aun así ordenaba mejor el trastero que tú."


class Falso:
    def __init__(self, error=None, moderacion=None, desactivados=()):
        self.error, self.moderacion, self.desactivados, self.publicados = error, moderacion, desactivados, []

    def get(self, ruta, clave=None):
        if ruta.startswith("playlistItems"):
            n = int(ruta[-22:])
            return {"items": [{"contentDetails": {"videoId": f"v{n}", "videoPublishedAt": (AHORA - dt.timedelta(minutes=n + 1)).isoformat()}}]}
        if ruta.startswith("videos"):
            return {"items": [{"id": i, "snippet": {"title": "Ordenando el trastero", "description": ""},
                               "statistics": {} if i in self.desactivados else {"commentCount": "3"},
                               "status": {"madeForKids": False, "privacyStatus": "public"}} for i in ruta.split("id=")[1].split(",")]}
        return {"items": []}

    def publicar(self, vid, texto):
        if self.error:
            raise RuntimeError(self.error)
        self.publicados.append(vid)
        return {"id": "h" + vid, "snippet": {"topLevelComment": {"snippet": {"moderationStatus": self.moderacion}}}}


def gemini(texto=BUENO, nota=9):
    return lambda sistema, datos: {"nota": nota, "vale": True} if "corrector" in sistema else {"comentario": texto}


def una(yt, registro, estado, ahora=AHORA, pedir=None):
    return c.pasada("es", yt, CUENTAS, CFG, registro, estado, ahora, False, pedir or gemini())


class Pruebas(unittest.TestCase):
    def test_filtros(self):
        for malo in ("Sígueme y verás más cosas de esas", "Mira www.algo.com que está muy bien", "Esto @pepe lo sabe muy bien",
                     "Qué coño hace ese trastero así", "Ni el gobierno ordena tan mal como tú", "Como dijo Platón: «la caja» es sombra",
                     "#trastero el de mi tumba sí ordenado", "x " * 150):
            self.assertIsNotNone(c.motivo_descarte(malo, []), malo)
        self.assertIsNone(c.motivo_descarte(BUENO, []))
        self.assertIsNotNone(c.motivo_descarte(BUENO.replace("trastero", "armario"), [{"texto": BUENO}]))

    def test_publica_uno_y_respeta_separacion_y_cuenta(self):
        yt, reg = Falso(), []
        una(yt, reg, {})
        self.assertEqual(yt.publicados, ["v0"])
        una(yt, reg, {}, AHORA + dt.timedelta(minutes=30))
        self.assertEqual(len(reg), 1)
        self.assertFalse(c.cuenta_libre(reg, CUENTAS[0]["id"], AHORA))

    def test_tope_de_cinco_al_dia(self):
        reg = [{"idioma": "es", "fecha": (AHORA - dt.timedelta(hours=2 * i + 2)).isoformat(), "cuenta_id": "x", "texto": "a", "video": "z"} for i in range(5)]
        self.assertFalse(c.puede_comentar(reg, "es", AHORA, CFG))
        self.assertTrue(c.puede_comentar(reg, "en", AHORA, CFG))

    def test_nota_baja_no_publica(self):
        yt = Falso()
        una(yt, [], {}, pedir=gemini(nota=5))
        self.assertEqual(yt.publicados, [])

    def test_comentarios_desactivados_y_temas(self):
        yt = Falso(desactivados=("v0",))
        una(yt, [], {})
        self.assertEqual(yt.publicados, ["v1"])
        self.assertTrue(c.TEMA_VETADO.search("Trump vuelve"))

    def test_rechazo_por_spam_y_retenido_paran_siete_dias(self):
        for yt in (Falso(error="YouTube HTTP 400: processingFailure"), Falso(moderacion="heldForReview")):
            estado = {}
            una(yt, [], estado)
            self.assertEqual(c.de_iso(estado["pausa_hasta"]), AHORA + dt.timedelta(days=7))

    def test_comentario_desaparecido(self):
        reg = [{"idioma": "es", "fecha": (AHORA - dt.timedelta(hours=3)).isoformat(), "cuenta_id": "x", "texto": "a",
                "video": "v1", "comentario_id": "h1", "estado": "publicado"}]
        estado = {}
        una(Falso(), reg, estado)
        self.assertEqual(reg[0]["estado"], "retenido")
        self.assertIn("pausa_hasta", estado)

    def test_apagado_no_hace_nada(self):
        self.assertFalse(c.leer("config.json")["activo"])
        self.assertEqual(c.main(False), 0)


if __name__ == "__main__":
    unittest.main()

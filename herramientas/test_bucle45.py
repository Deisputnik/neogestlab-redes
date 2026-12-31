"""Estructura de bucle del 31/12/2026 (herramientas/bucle45.py): lo que el dueño exige, comprobado sin red."""
import copy, datetime as dt, json, os, sys, unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bucle45 as BU
import calidad_api as CA
import coherencia as CO

GUION = {
    "slug": "prueba", "_bucle": True, "_historia": True, "set": "salon3d", "titulo_fijo": "CUANDO HACES UN CURSO DE HIPNOSIS", "titulo_capitulo": "La hipnosis",
    "premisa_una_frase": "El padre hipnotiza al Nene para echarlo pero necesita que le suba la compra", "giro": "echarlo le deja sin quien suba la compra",
    "moraleja": "Quiso borrar al vecino y se quedó sin porteador.", "bucle": "la curiosidad del Nene remite al curso del arranque",
    "fuente_sabias": {"dato": "Braid quiso cambiar el nombre hipnosis por otro", "fuente": "Enciclopedia", "url": "https://example.org/braid"},
    "escenas": [
        {"e": "gancho", "h": "jambo", "t": "¿Tú harías un curso así? Mira esto.", "plano": "primerplano"},
        {"e": "gag", "h": "padre", "t": "Hipnosis, chaval. Palmada y olvidas dónde vivo."},
        {"e": "gag", "h": "jambo", "t": "¿Dónde vive quién, nene? No me suena."},
        {"e": "gag", "h": "padre", "t": "¡Funciona, cojones! Anda, súbeme la compra.", "risa": True},
        {"e": "gag", "h": "jambo", "t": "¿A un desconocido? Veinte euros el viaje.", "giro": True},
        {"e": "gag", "h": "padre", "t": "¡Coño! ¡Acuérdate de mí, que pesa la compra!"},
        {"e": "moraleja", "h": "neo", "t": "Quiso borrar al vecino y se quedó sin porteador."},
        {"e": "absurdo", "h": "jambo", "t": "¿Sabías que el que puso nombre a la hipnosis se arrepintió?", "plano": "primerplano"},
    ],
}


def cambia(f):
    g = copy.deepcopy(GUION)
    f(g)
    return " · ".join(BU.validar(g))


class Estructura(unittest.TestCase):
    def test_el_bueno_pasa(self):
        self.assertEqual(BU.validar(GUION), [])

    def test_rechaza_lo_que_falta(self):
        self.assertIn("habla al espectador", cambia(lambda g: g["escenas"][0].update(t="Mi suegro hace cursos muy raros.")))
        self.assertIn("orden de escenas", cambia(lambda g: g["escenas"].pop(-2)))
        self.assertIn("orden de escenas", cambia(lambda g: g["escenas"].pop(-1)))
        self.assertIn("Sabías", cambia(lambda g: g["escenas"][-1].update(t="Suscríbete, anda, que es gratis.")))
        self.assertIn("fuente_sabias", cambia(lambda g: g.pop("fuente_sabias")))
        self.assertIn("bucle", cambia(lambda g: g["escenas"][0].update(h="rosa", t="¿Tú harías un curso así? Mira esto.")))
        self.assertIn("menos de 45", cambia(lambda g: [e.update(t=e["t"] + " y además otra cosa más larga todavía") for e in g["escenas"][1:6]]))
        self.assertIn("dos como máximo", cambia(lambda g: g["escenas"][2].update(h="rosa")))

    def test_el_nene_presentador_no_cuenta(self):
        g = copy.deepcopy(GUION)
        for e, h in zip(g["escenas"][1:6], ("felipe", "novia", "felipe", "novia", "felipe")):
            e["h"] = h
        self.assertEqual(sorted(BU.pareja(g)), ["felipe", "novia"])

    def test_rotacion(self):
        self.assertIn("rotación", " ".join(BU.validar_tanda([GUION, {**GUION, "slug": "b"}], hechos=[])["b"]))

    def test_puerta_del_dueno(self):
        ahora = dt.datetime(2027, 1, 2, 12, tzinfo=dt.timezone.utc)
        with mock.patch.object(BU, "horas_de_espera", return_value=6.0), mock.patch.object(BU, "vetos", return_value={}):
            self.assertEqual(BU.puerta({**GUION, "generado": "2027-01-02T09:00:00Z"}, ahora)[0], "espera")
            self.assertEqual(BU.puerta({**GUION, "generado": "2027-01-02T05:00:00Z"}, ahora)[0], "ok")
        with mock.patch.object(BU, "vetos", return_value={"prueba": "no me gusta"}):
            self.assertEqual(BU.puerta(GUION, ahora), ("veto", "no me gusta"))

    def test_leido_por_el_dueno(self):
        ahora = dt.datetime(2027, 1, 2, 12, tzinfo=dt.timezone.utc)
        g = {**GUION, "generado": "2027-01-02T11:00:00Z"}
        with mock.patch.object(BU, "horas_de_espera", return_value=6.0), mock.patch.object(BU, "vetos", return_value={}):
            with mock.patch.object(BU, "leidos_por_el_dueno", return_value={g["slug"]: BU.huella_texto(g)}):
                self.assertEqual(BU.puerta(g, ahora)[0], "ok")          # el dueño ya leyó ESTE texto: no espera
                otro = {**g, "escenas": [dict(e) for e in g["escenas"]]}
                otro["escenas"][0]["t"] = str(otro["escenas"][0].get("t", "")) + " cambiado"
                self.assertEqual(BU.puerta(otro, ahora)[0], "espera")   # una palabra distinta: la lectura ya no vale
            with mock.patch.object(BU, "leidos_por_el_dueno", return_value={}):
                self.assertEqual(BU.puerta(g, ahora)[0], "espera")
        with mock.patch.object(BU, "vetos", return_value={g["slug"]: "no"}), mock.patch.object(BU, "leidos_por_el_dueno", return_value={g["slug"]: BU.huella_texto(g)}):
            self.assertEqual(BU.puerta(g, ahora)[0], "veto")            # el veto manda sobre la lectura


class Filtro(unittest.TestCase):
    BUENA = {"historia_en_dos_frases": "x", "se_entiende": True, "replicas_que_no_se_entienden": [], "depende_de_algo_no_visto": [],
             "neo_sale_de_la_historia": True, "golpe_funciona": True}

    def test_tres_lecturas_tienen_que_coincidir(self):
        ok = [dict(self.BUENA)] * 3
        igual = [{"grado": "igual"}] * 3
        self.assertEqual(CO.motivos_bucle(ok, igual), [])
        self.assertEqual(CO.motivos_bucle(ok, igual[:2] + [{"grado": "otra", "diferencia": "otra cosa"}]), [])   # 2 de 3 bastan
        self.assertTrue(CO.motivos_bucle(ok, igual[:1] + [{"grado": "otra", "diferencia": "otra cosa"}] * 2))
        mala = {**self.BUENA, "depende_de_algo_no_visto": ["veinte euros"]}
        self.assertEqual(CO.motivos_bucle(ok[:2] + [mala], igual), [])
        self.assertTrue(CO.motivos_bucle(ok[:1] + [mala] * 2, igual))

    def test_calidad_no_aprueba_lo_que_no_se_entiende(self):
        d = CA.politica_entiende({"aprobado": True, "nota": 94, "se_entiende_solo_video": False}, {})
        self.assertFalse(d["aprobado"])
        self.assertLessEqual(d["nota"], 60)
        self.assertFalse(CA.politica_entiende({"aprobado": True, "nota": 94}, {"_bucle": True})["aprobado"])
        self.assertTrue(CA.politica_entiende({"aprobado": True, "nota": 94}, {})["aprobado"])


if __name__ == "__main__":
    unittest.main()

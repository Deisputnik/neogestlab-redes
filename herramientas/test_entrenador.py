import datetime as dt
import os
import random
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entrenador as E

AHORA = dt.datetime(2026, 12, 22, tzinfo=dt.timezone.utc)


def fila(i, nota, dias=5, **r):
    return {"clave": f"v{i}", "marca": "neogest", "linea": "jambo", "titulo": f"v{i}", "publicado": AHORA - dt.timedelta(days=dias), "nota": nota, "rasgos": r}


class Puntuar(unittest.TestCase):
    def test_compara_con_su_epoca_no_con_el_total(self):
        # el canal cae a la décima parte: un vídeo normal de cada época debe quedar en torno a 1×
        posts = [{"canal": "c", "red": "youtube", "vistas": 1000 if d > 30 else 100, "publicado": (AHORA - dt.timedelta(days=d)).isoformat()} for d in range(3, 60)]
        E.puntuar(posts, AHORA)
        self.assertTrue(all(abs(p["nota"]) < 0.1 for p in posts if not 20 < (AHORA - p["_f"]).days < 40))

    def test_fuera_recientes_publicidad_y_tiktok_a_cero(self):
        base = [{"canal": "c", "red": "tiktok", "vistas": 50, "publicado": (AHORA - dt.timedelta(days=d)).isoformat()} for d in range(3, 20)]
        raros = [{"canal": "c", "red": "tiktok", "vistas": 0, "publicado": (AHORA - dt.timedelta(days=5)).isoformat()},
                 {"canal": "c", "red": "tiktok", "vistas": 9999, "excluido": True, "publicado": (AHORA - dt.timedelta(days=5)).isoformat()},
                 {"canal": "c", "red": "tiktok", "vistas": 10, "publicado": (AHORA - dt.timedelta(hours=5)).isoformat()}]
        E.puntuar(base + raros, AHORA)
        self.assertEqual([p["nota"] for p in raros], [None] * 3)
        self.assertTrue(all(p["nota"] is not None for p in base))


class Lecciones(unittest.TestCase):
    def test_con_ruido_casi_nunca_hay_leccion(self):
        malas = 0
        for s in range(20):
            z = random.Random(s)
            fs = [fila(i, z.gauss(0, 1.2), ambito=z.choice("abcd"), gancho_tipo=z.choice("xyz"), protagonista=z.choice("pqr")) for i in range(80)]
            malas += any(x["tipo"] == "confirmada" for x in E.lecciones(fs, "jambo"))
        self.assertLessEqual(malas, 5)

    def test_un_efecto_real_se_confirma_en_su_sentido(self):
        z = random.Random(1)
        fs = [fila(i, z.gauss(1.5 if i % 3 == 0 else 0, 0.8), ambito="casa" if i % 3 == 0 else "barrio") for i in range(60)]
        d = {x["valor"]: x for x in E.lecciones(fs, "jambo")}
        self.assertEqual((d["casa"]["tipo"], d["casa"]["sentido"]), ("confirmada", "mas"))
        self.assertEqual(d["barrio"]["sentido"], "menos")


class Prueba(unittest.TestCase):
    def estado(self, dias):
        return {"jambo": {"historial": [], "prueba": {"rasgo": "ambito", "valor": "casa", "hipotesis": "h", "motivo": "m", "estado": "en marcha", "hechos": 0, "publicados": 0,
                                                      "empezada": (AHORA - dt.timedelta(days=dias)).isoformat()}}}

    def cerrar(self, notas, dias=10):
        e = self.estado(dias)
        E.revisar_prueba("jambo", [fila(i, n, dias=4, ambito="casa") for i, n in enumerate(notas)] + [fila(99, 3, dias=20, ambito="casa")], e, AHORA)
        return e["jambo"]

    def test_decide(self):
        self.assertEqual(self.cerrar([1] * 6)["historial"][0]["estado"], "funciona")
        self.assertEqual(self.cerrar([-1] * 6)["historial"][0]["estado"], "descartada")
        self.assertEqual(self.cerrar([0.1] * 6)["historial"][0]["estado"], "sin efecto claro")
        self.assertEqual(self.cerrar([1] * 3, dias=29)["historial"][0]["estado"], "sin datos suficientes")

    def test_sigue_y_no_cuenta_lo_anterior(self):
        self.assertEqual(self.cerrar([1] * 3)["prueba"]["hechos"], 3)

    def test_no_repite_lo_recien_probado(self):
        e = self.cerrar([-1] * 6)
        lec = [{"rasgo": "ambito", "valor": "casa", "sentido": "mas", "tipo": "pista", "dif": 1, "efecto": 2, "n": 9}]
        E.nueva_prueba("jambo", [fila(i, 1, ambito="casa") for i in range(12)], lec, {"jambo": e}, AHORA)
        self.assertIsNone(e["prueba"])


class Series(unittest.TestCase):
    def test_cada_serie_en_su_linea(self):
        def post(marca, canal, formato, i, pieza=None):
            return {"marca": marca, "canal": canal, "formato": formato, "id_red": i, "pieza": pieza, "titulo": i, "_f": AHORA, "nota": 0.5, "vistas": 1}
        filas = E.reunir([post("neogest", "neogest-youtube", "¿Sabías que?", "a", "x_sabias_que_1"),
                          post("rosendo", "rosendo-youtube-es", "Rosendo", "zz1"), post("rosendo", "rosendo-youtube-en", "Rosendo", "zz2")])
        self.assertEqual(sorted(f["linea"] for f in filas), ["rosendo_en", "rosendo_es", "sabias"])
        estado = {k: {"prueba": None, "historial": []} for k in E.LINEAS}
        app = E.para_app({k: [] for k in E.LINEAS}, estado, filas, AHORA)
        self.assertEqual([x["linea"] for x in app["lineas"]].count("rosendo"), 1)

    def test_diario_una_entrada_por_dia_y_treinta_dias(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(E, "RAIZ", d):
            os.mkdir(os.path.join(d, "equipo"))
            for i in range(35):
                E.anotar_diario([f"- El Jambo: día {i}"], AHORA + dt.timedelta(days=i))
            E.anotar_diario(["- El Jambo: repetido"], AHORA + dt.timedelta(days=34))
            s = open(os.path.join(d, "equipo", "mejora_diaria.md"), encoding="utf-8").read()
        self.assertEqual(s.count("\n## "), 30)
        self.assertIn("repetido", s)
        self.assertNotIn("día 34", s)


if __name__ == "__main__":
    unittest.main()

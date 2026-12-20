#!/usr/bin/env python3
"""Pruebas de retencion.py con respuestas simuladas (sin red, sin secretos).
Uso: python3 herramientas/test_retencion.py"""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import retencion as rt  # noqa: E402

UTC = dt.timezone.utc
AHORA = dt.datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


def curva_lineal(ini=1.2, fin=0.2, puntos=100):
    return [{"elapsedVideoTimeRatio": round((i + 1) / puntos, 2), "audienceWatchRatio": ini + (fin - ini) * i / (puntos - 1),
             "relativeRetentionPerformance": 0.5} for i in range(puntos)]


def respuesta(filas):
    if not filas:
        return {"columnHeaders": [], "rows": []}
    cols = list(filas[0].keys())
    return {"columnHeaders": [{"name": c} for c in cols], "rows": [[f[c] for c in cols] for f in filas]}


class Consulta:
    """Simula la Analytics API; `ret3` fija la retención a los 3 s (inicio de la curva) según el vídeo."""
    def __init__(self, ret_por_video, paises=None, falla_engaged=False):
        self.ret, self.paises, self.falla_engaged, self.llamadas = ret_por_video, paises or {}, falla_engaged, []

    def __call__(self, params, tok):
        self.llamadas.append(dict(params))
        assert tok == "TOK"
        vid = (params.get("filters") or "").replace("video==", "")
        dim = params.get("dimensions")
        if dim == "elapsedVideoTimeRatio":
            ini = self.ret.get(vid, 1.0)
            return respuesta(curva_lineal(ini, ini / 4))
        if dim == "country" and vid:
            return respuesta(self.paises.get(vid, []))
        if not dim:
            if self.falla_engaged and "engagedViews" in params["metrics"]:
                raise RuntimeError("HTTP 400: engagedViews no admitida")
            f = {"views": 1000, "averageViewDuration": 15.0, "averageViewPercentage": 40.0}
            if "engagedViews" in params["metrics"]:
                f["engagedViews"] = 400
            return respuesta([f])
        if dim == "country":
            return respuesta([{"country": "MX", "views": 700, "estimatedMinutesWatched": 70}, {"country": "ES", "views": 300, "estimatedMinutesWatched": 20}])
        if dim == "deviceType":
            return respuesta([{"deviceType": "MOBILE", "views": 900, "estimatedMinutesWatched": 80}, {"deviceType": "TV", "views": 100, "estimatedMinutesWatched": 10}])
        if dim == "insightTrafficSourceType":
            return respuesta([{"insightTrafficSourceType": "SHORTS", "views": 990, "estimatedMinutesWatched": 90}])
        raise AssertionError(params)


def crear_pieza(raiz, n, ret_id, dur=50, escenas=9, cabra=False, giro_texto="", guino=None, extra_post=None, publicado=None, tiktok=None):
    slug = f"{n:03d}_jambo_prueba"
    d = os.path.join(raiz, "publicados", slug)
    os.makedirs(d)
    esc = [{"e": "gancho", "h": "jambo", "v": "uno dos tres cuatro cinco seis", "risa": False}]
    esc += [{"e": "gag", "h": "rosa", "v": "palabra " * 6 + str(i), "risa": i == 3} for i in range(escenas - 2)]
    esc += [{"e": "remate", "h": "neo", "v": "dato final del giro importante"}]
    if cabra:
        esc[2]["cabra"] = {"dir": "izq"}
    g = {"titulo_fijo": f"CUANDO PASA {n}", "set": "salon2" if n % 2 else "cocina2", "ambito": "casa" if n % 2 else "dinero", "giro": giro_texto, "escenas": esc}
    if guino:
        g["guino_pais"] = guino
    post = {"texto": f"CUANDO PASA {n}\nlinea 2", "_duracion_s": dur, "formato": "jambo"}
    post.update(extra_post or {})
    res = {"media_id": str(1000 + n), "publicado": publicado or (AHORA - dt.timedelta(days=5)).isoformat(),
           "youtube": {"video_id": ret_id, "titulo": f"Cuando pasa {n} 🏠 #Shorts"}}
    if tiktok:
        res["tiktok"] = {"id": tiktok}
    for nombre, c in (("guion.json", g), ("post.json", post), ("resultado.json", res)):
        with open(os.path.join(d, nombre), "w", encoding="utf-8") as f:
            json.dump(c, f)
    return slug


class TestCurva(unittest.TestCase):
    def test_interpolacion_y_claves(self):
        c = [(r, v) for r, v, _ in [(f["elapsedVideoTimeRatio"], f["audienceWatchRatio"], 0) for f in curva_lineal(1.0, 0.0)]]
        self.assertAlmostEqual(rt.valor_en(c, 0.5), 0.5, places=1)
        k = rt.claves_curva(c, 60)
        self.assertAlmostEqual(k["ret_3s"], 95.0, delta=1.5)          # 3/60 = 0,05 de un vídeo que cae de 100 a 0
        self.assertAlmostEqual(k["ret_50"], 50.0, delta=1.5)
        self.assertAlmostEqual(k["ret_final"], 0.0, delta=0.1)
        self.assertIn("caida_max_t_s", k)

    def test_mayor_caida_localizada(self):
        c = [(i / 100, 1.0) for i in range(1, 21)] + [(i / 100, 0.4) for i in range(21, 101)]
        k = rt.claves_curva(c, 50)
        self.assertEqual(k["caida_max_ratio"], 0.21)
        self.assertAlmostEqual(k["caida_max_pts"], 60.0, places=1)
        self.assertAlmostEqual(k["caida_max_t_s"], 10.5, places=1)

    def test_video_corto_no_da_10s(self):
        k = rt.claves_curva([(0.5, 1.0), (1.0, 0.5)], 8)
        self.assertNotIn("ret_10s", k)
        self.assertIn("ret_3s", k)


class TestRasgosYExclusiones(unittest.TestCase):
    def test_exclusion_tiktok_y_publicidad(self):
        self.assertTrue(rt.excluida({}, {"tiktok": {"id": "7715900567536569633"}}))
        self.assertTrue(rt.excluida({"promocionado": True}, {}))
        self.assertTrue(rt.excluida({"publicidad_pago": "meta"}, {}))
        self.assertFalse(rt.excluida({"texto": "hola"}, {"media_id": "1"}))

    def test_rasgos_guion(self):
        esc = [{"e": "gancho", "v": "uno dos tres cuatro", "t": ""}, {"e": "gag", "v": "palabra palabra palabra", "risa": False},
               {"e": "gag", "v": "el boleto roto tenía firma", "risa": True}, {"e": "remate", "v": "fin del dato", "cabra": {"x": 1}}]
        r = rt.rasgos_guion({"escenas": esc, "giro": "El boleto roto tenía la firma del vecino", "guino_pais": "mx"}, {"_duracion_s": 60}, slug="12_jambo")
        self.assertEqual(r["palabras_gancho"], "≤8")
        self.assertEqual(r["n_escenas"], "≤8")
        self.assertTrue(r["cabra"])
        self.assertEqual(r["guino_pais"], "MX")
        self.assertIsNotNone(r["t_giro_s"])
        self.assertEqual(r["franja_duracion"], "51-60 s")

    def test_campos_ausentes_toleran(self):
        r = rt.rasgos_guion({}, {}, slug="x")
        self.assertIsNone(r["cabra"])
        self.assertIsNone(r["guino_pais"])
        self.assertIsNone(r["franja_giro"])

    def test_cargar_piezas_excluye(self):
        with tempfile.TemporaryDirectory() as raiz:
            crear_pieza(raiz, 1, "AAA")
            crear_pieza(raiz, 2, "BBB", tiktok="7715900567536569633")
            piezas, fuera = rt.cargar_piezas(raiz, AHORA)
            self.assertEqual(fuera, 1)
            self.assertEqual([p["slug"] for p in piezas], ["001_jambo_prueba"])


class TestAPI(unittest.TestCase):
    def montar(self, n=10, **kw):
        raiz = tempfile.mkdtemp()
        for i in range(1, n + 1):
            crear_pieza(raiz, i, f"V{i:02d}", dur=30 if i <= n // 2 else 58, cabra=(i % 3 == 0), **kw)
        piezas, fuera = rt.cargar_piezas(raiz, AHORA)
        for p in piezas:      # la duración la da la Data API en producción
            p["metricas"]["youtube"] = {"duracion_s": p["rasgos"].get("duracion_s") or 40}
        return piezas

    def test_sin_alcance_dice_exactamente_que_falta(self):
        piezas = self.montar()
        fuentes = {}
        ok, canal = rt.leer_api(piezas, fuentes, AHORA, consulta=Consulta({}), token=("TOK", "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl"))
        self.assertFalse(ok)
        self.assertIn("FALTA el alcance https://www.googleapis.com/auth/yt-analytics.readonly", fuentes["youtube_analytics"])
        self.assertIn("equipo/youtube_analytics_alcance.md", fuentes["youtube_analytics"])
        self.assertTrue(all(not p["m"] for p in piezas))

    def test_sin_secretos(self):
        for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"):
            os.environ.pop(k, None)
        fuentes = {}
        ok, _ = rt.leer_api([], fuentes, AHORA)
        self.assertFalse(ok)
        self.assertIn("FALTAN los secretos", fuentes["youtube_analytics"])

    def test_con_alcance_lee_curvas_y_saca_reglas(self):
        piezas = self.montar(12)
        ret = {f"V{i:02d}": (1.0 if i <= 6 else 0.5) for i in range(1, 13)}    # las 6 primeras (30 s) retienen más a los 3 s
        c = Consulta(ret, falla_engaged=True)
        fuentes = {}
        ok, canal = rt.leer_api(piezas, fuentes, AHORA, consulta=c, token=("TOK", rt.SCOPE))
        self.assertTrue(ok)
        self.assertIn("ok (12 vídeos", fuentes["youtube_analytics"])
        self.assertEqual(canal["origen_trafico"]["SHORTS"]["pct_vistas"], 100.0)
        self.assertEqual(canal["paises"]["MX"]["pct_vistas"], 70.0)
        res = rt.analizar(piezas, fuentes, True, canal, None, 12, 0, None)
        self.assertEqual(res["metrica"], "ret_3s")
        self.assertEqual(res["modo"], "YouTube Analytics API")
        dur = [g for g in res["grupos"] if g["rasgo"] == "franja_duracion"]
        self.assertTrue(dur)
        corto = [g for g in dur if g["valor"] == "≤35 s"][0]
        self.assertGreater(corto["diff"], 10)
        self.assertEqual(corto["n"], 6)
        self.assertEqual(corto["senal"], "diferencia clara")
        self.assertTrue(any("duración" in r and "N=6" in r for r in res["reglas"]))
        # sin llamadas con el vídeo excluido ni escrituras: solo GET a reports
        self.assertTrue(all("filters" in p or "dimensions" in p for p in c.llamadas))

    def test_md_respeta_formato(self):
        piezas = self.montar(12)
        ret = {f"V{i:02d}": (1.0 if i <= 6 else 0.5) for i in range(1, 13)}
        fuentes = {}
        ok, canal = rt.leer_api(piezas, fuentes, AHORA, consulta=Consulta(ret), token=("TOK", rt.SCOPE))
        res = rt.analizar(piezas, fuentes, ok, canal, None, 12, 0, None)
        res["paises_top"] = None
        L = rt.construir_md(res, "- hipótesis: la gente se va a los 3 s (N=6).", "redactado por prueba", AHORA)
        self.assertLessEqual(len(L), rt.MAX_LINEAS)
        self.assertTrue(L[0].startswith("# Retención"))
        self.assertTrue(any(l.startswith("- ") and "N=" in l for l in L[:25]))
        self.assertTrue(L[25].startswith("## Estado de las fuentes"))      # las 25 primeras líneas son solo lecciones y cabecera
        self.assertTrue(all(not l.startswith("## ") for l in L[:25]))

    def test_seccion_promos_con_y_sin_datos(self):
        piezas = self.montar(12)
        for i, pz in enumerate(piezas):
            pz["rasgos"]["tipo"] = "promo_o_otro" if i < 4 else "jambo"
        ret = {f"V{i:02d}": (0.6 if i <= 4 else 1.0) for i in range(1, 13)}
        fuentes = {}
        ok, canal = rt.leer_api(piezas, fuentes, AHORA, consulta=Consulta(ret), token=("TOK", rt.SCOPE))
        res = rt.analizar(piezas, fuentes, ok, canal, None, 12, 0, None)
        self.assertIn("promos N=4 frente a resto N=8", res["promos"]["estado"])
        self.assertEqual(len(res["promos"]["ganchos"]), 3)
        res["paises_top"] = None
        L = rt.construir_md(res, "", "prueba", AHORA)
        self.assertTrue(any(l.startswith("## Promos de app") for l in L))
        self.assertTrue(all(not l.startswith("## ") for l in L[:25]))
        self.assertIn("muy poco fiable", rt.seccion_promos(piezas[:2], "ret_3s")["estado"] if piezas[:2] and piezas[0]["m"].get("ret_3s") is not None else "muy poco fiable")
        self.assertEqual(rt.seccion_promos([], None)["ganchos"], [])

    def test_texto_largo_se_recorta_a_120(self):
        res = {"modo": "x", "n_piezas": 1, "n_total": 1, "excluidas": 0, "metrica_nombre": "m", "reglas": ["- a N=3"], "reglas_tiempo": [],
               "fuentes": {}, "faltan": None, "mejores": [], "peores": [], "guinos": {"estado": "e"}, "paises_top": None, "canal_resumen": None}
        L = rt.construir_md(res, "\n".join(f"- linea {i}" for i in range(300)), "n", AHORA)
        self.assertEqual(len(L), rt.MAX_LINEAS)


class TestStudioRespaldo(unittest.TestCase):
    def test_une_por_titulo_y_salta_repetidos(self):
        studio = {"_fecha": "2026-12-11", "videos_top50_por_vistas": [
            {"titulo": "Cuando pasa 1", "pct_se_queda_viendo": 50.0, "pct_medio_visto": 30.0, "duracion_media_s": 15, "vistas": 900, "visualizaciones_interesadas": 400, "duracion_s": 50},
            {"titulo": "Cuando pasa 2", "pct_se_queda_viendo": 20.0, "pct_medio_visto": 30.0, "duracion_media_s": 15, "vistas": 900, "visualizaciones_interesadas": 400, "duracion_s": 50},
            {"titulo": "Cuando pasa 2", "pct_se_queda_viendo": 25.0, "pct_medio_visto": 30.0, "duracion_media_s": 15, "vistas": 900, "visualizaciones_interesadas": 400, "duracion_s": 50}]}
        with tempfile.TemporaryDirectory() as raiz:
            crear_pieza(raiz, 1, "A1")
            crear_pieza(raiz, 2, "A2")
            crear_pieza(raiz, 3, "A3")
            piezas, _ = rt.cargar_piezas(raiz, AHORA)
            n = rt.emparejar_studio(piezas, studio)
            self.assertEqual(n, 1)
            self.assertEqual(piezas[0]["m"]["se_queda_pct"], 50.0)
            self.assertEqual(piezas[0]["m"]["fuente"], "studio")
            self.assertFalse(piezas[1]["m"])      # título repetido: no se une

    def test_norm_titulo_ignora_emoji_y_shorts(self):
        self.assertEqual(rt.norm_titulo("Cuando pasa 1 🏠 #Shorts"), rt.norm_titulo("Cuando pasa 1"))

    def test_carga_la_ultima_foto(self):
        with tempfile.TemporaryDirectory() as d:
            for f in ("2026-12-01.json", "2026-12-11.json", "notas.md"):
                with open(os.path.join(d, f), "w") as fh:
                    json.dump({"x": f}, fh)
            self.assertEqual(rt.cargar_studio(d)["_fecha"], "2026-12-11")
            self.assertIsNone(rt.cargar_studio(os.path.join(d, "no_existe")))

    def test_metrica_de_respaldo_es_se_queda(self):
        piezas = []
        for i in range(8):
            piezas.append({"slug": f"s{i}", "titulo": "t", "rasgos": {"franja_duracion": "≤35 s" if i < 4 else ">60 s"},
                           "m": {"se_queda_pct": 30.0 + (15 if i >= 4 else 0) + i * 0.1, "duracion_media_s": 12 + i}})
        res = rt.analizar(piezas, {}, False, {}, {"_fecha": "2026-12-11"}, 8, 0, None)
        self.assertEqual(res["metrica"], "se_queda_pct")
        self.assertIn("Studio", res["modo"])
        self.assertTrue(res["reglas"])


class TestGuinos(unittest.TestCase):
    def test_sin_guinos_tolera(self):
        r = rt.analisis_guinos([{"slug": "a", "rasgos": {}, "m": {"ret_3s": 50}}], "ret_3s")
        self.assertEqual(r["n_con"], 0)
        self.assertIn("Aún no hay piezas", r["estado"])

    def test_compara_pais_por_video_con_api(self):
        def pz(slug, guino, mx_vistas, mx_pct):
            return {"slug": slug, "rasgos": {"guino_pais": guino}, "m": {"ret_3s": 60},
                    "paises": {"MX": {"vistas": mx_vistas, "pct_visto": mx_pct}, "ES": {"vistas": 1000 - mx_vistas, "pct_visto": 30}}}
        piezas = [pz("a", "MX", 400, 55.0), pz("b", None, 200, 40.0), pz("c", None, 300, 44.0)]
        r = rt.analisis_guinos(piezas, "ret_3s")
        d = r["por_pais"]["MX"]
        self.assertEqual(d["peso_pais_con_guino_pct"], 40.0)
        self.assertEqual(d["peso_pais_sin_guino_pct"], 25.0)
        self.assertEqual(d["pct_visto_pais_con"], 55.0)
        self.assertEqual(d["pct_visto_pais_sin"], 42.0)
        self.assertIn("muy poco fiable", d["fiabilidad"])

    def test_sin_desglose_por_pais_lo_dice(self):
        piezas = [{"slug": "a", "rasgos": {"guino_pais": "AR"}, "m": {"se_queda_pct": 50}}, {"slug": "b", "rasgos": {}, "m": {"se_queda_pct": 40}}]
        r = rt.analisis_guinos(piezas, "se_queda_pct")
        self.assertIn("sin desglose por país por vídeo", r["por_pais"]["AR"]["metodo"])
        self.assertEqual(r["por_pais"]["AR"]["metrica_con"], 50.0)


class TestPaises(unittest.TestCase):
    def test_pct_pais_api_y_escritura_idempotente(self):
        canal = {"paises": {"MX": {"pct_vistas": 20.0, "pct_tiempo": 25.0}, "ES": {"pct_vistas": 0.3, "pct_tiempo": 0.1}, "ZZ": {"pct_vistas": 5, "pct_tiempo": 5}},
                 "ventana": "2026-11-13 a 2026-12-11"}
        datos = rt.pct_pais(canal, None)
        self.assertEqual(datos[0], {"MX": 20.0})
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "x", "audiencia_paises.json")
            self.assertTrue(rt.escribir_paises(datos, AHORA, ruta))
            self.assertFalse(rt.escribir_paises(datos, AHORA, ruta))          # sin cambios: no reescribe
            j = json.load(open(ruta))
            self.assertEqual(j["paises"], {"MX": 20.0})
            self.assertEqual(j["fecha"], "2026-12-11")

    def test_pct_pais_studio_de_respaldo(self):
        studio = {"_fecha": "2026-12-11", "canal_28d": {"paises_detalle": [{"iso": "MX", "pct_vistas": 23.6, "pct_tiempo": 29.7}, {"iso": "BR", "pct_vistas": 0.4, "pct_tiempo": 0.4}]}}
        datos = rt.pct_pais({}, studio)
        self.assertEqual(datos[0], {"MX": 23.6})
        self.assertIn("Studio", datos[2])
        self.assertIsNone(rt.pct_pais({}, None))


class TestSeguridad(unittest.TestCase):
    def test_limpiar_oculta_secretos(self):
        os.environ["YOUTUBE_REFRESH_TOKEN"] = "SECRETO-1234"
        try:
            self.assertNotIn("SECRETO-1234", rt.ap.limpiar("fallo con SECRETO-1234 y access_token=abc"))
        finally:
            del os.environ["YOUTUBE_REFRESH_TOKEN"]


if __name__ == "__main__":
    unittest.main()

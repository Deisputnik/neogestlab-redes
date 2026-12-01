#!/usr/bin/env python3
"""Pruebas del criterio v7/antiguo (herramientas/version_guion.py), de su uso en calidad_api.py y del montaje v7. Sin red ni API."""
import copy, glob, json, os, shutil, sys, tempfile, unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import version_guion as vg
import calidad_api as ca
import montar_episodio as me

EJEMPLOS = sorted(glob.glob(os.path.join(os.path.dirname(AQUI), "equipo", "guiones_gemini", "ejemplos_v7", "*.json")))


def v7():
    with open(EJEMPLOS[0], encoding="utf-8") as f:
        return json.load(f)


def antiguo(gen="2026-11-28T18:21:23Z"):
    """Guion como los de 544/547: sin ningún campo v7, `_generado` anterior al corte."""
    g = v7()
    for k in vg.V7_CLAVES + ("avance_siguiente", "golpes_humor_negro", "siembra", "memoria_nueva"):
        g.pop(k, None)
    for e in g["escenas"]:
        e.pop("risa", None)
        e.pop("por_que_hace_gracia", None)
    g["escenas"] = [e for e in g["escenas"] if e.get("e") != "pregunta"]
    g["_generado"] = gen
    return g


class Criterio(unittest.TestCase):
    def test_antiguo_por_fecha_sin_campos(self):
        self.assertFalse(vg.es_v7(antiguo()))
        self.assertFalse(vg.es_v7({**antiguo(), "_generado": "2026-11-30T15:59:59Z"}))
        self.assertFalse(vg.es_v7({"generado": "2026-11-20T10:00:00Z", "escenas": []}))   # campo sin guion bajo (pendientes/)

    def test_v7_por_fecha_aunque_falten_campos(self):
        # un guion NUEVO sin campos v7 no puede pasar por antiguo
        for f in ("2026-11-30T16:00:00Z", "2026-12-01T06:11:09Z", "2026-12-01T08:00:00+01:00"):
            self.assertTrue(vg.es_v7({**antiguo(), "_generado": f}), f)
        self.assertTrue(vg.comprobaciones_guion({**antiguo(), "_generado": "2026-12-01T06:11:09Z"}))

    def test_v7_por_campos_aunque_la_fecha_sea_vieja(self):
        for k in vg.V7_CLAVES:
            self.assertTrue(vg.es_v7({**antiguo(), k: 1}), k)

    def test_sin_fecha_o_ilegible_es_v7(self):
        g = antiguo(); g.pop("_generado")
        self.assertTrue(vg.es_v7(g))
        self.assertTrue(vg.es_v7({**antiguo(), "_generado": "ayer"}))
        self.assertTrue(vg.es_v7(None))

    def test_antiguo_no_tiene_faltas(self):
        self.assertEqual(vg.comprobaciones_guion(antiguo()), [])
        self.assertEqual(vg.comprobaciones_pieza(antiguo(), [{"escenas": []}], {"_fuentes": []}), [])

    def test_ejemplos_v7_completos(self):
        for f in EJEMPLOS:
            g = json.load(open(f, encoding="utf-8"))
            self.assertEqual(vg.comprobaciones_guion(g), [], os.path.basename(f))

    def test_v7_incompleto_detecta_cada_bloque(self):
        casos = {"pregunta_existencial": "PREGUNTA", "caso_real": "CASO REAL", "titulo_capitulo": "CAPITULO", "gancho_favorito": "FAVORITO", "avance_siguiente": "AVANCE"}
        for k, txt in casos.items():
            g = v7(); g.pop(k)
            self.assertTrue(any(txt in m for m in vg.comprobaciones_guion(g)), k)
        g = v7()
        for e in g["escenas"]:
            e.pop("risa", None)
        self.assertTrue(any("RISAS" in m for m in vg.comprobaciones_guion(g)))

    def test_motivos_v(self):
        self.assertEqual(len(vg.motivos_v(["V1: sin caso", "Bloqueo V2 (biblia v7)", "falta gancho_favorito", "El Jambo que sabe v5.3 ok", "LUFS -12"])), 3)


class Politica(unittest.TestCase):
    def test_v7_con_faltas_nunca_aprobado(self):
        g = v7()
        accion, d, _ = vg.politica_version({"aprobado": True, "nota": 95, "motivos": []}, g, ["V1 falta"], 0)
        self.assertEqual((accion, d["aprobado"], d["nota"]), ("forzar", False, 89))
        self.assertIn("V1 falta", d["motivos"])

    def test_v7_completo_pasa_tal_cual(self):
        self.assertEqual(vg.politica_version({"aprobado": True, "nota": 92}, v7(), [], 0)[0], "ok")

    def test_antiguo_con_motivos_v_se_reintenta_y_luego_se_retiran(self):
        d = {"aprobado": False, "nota": 79, "motivos": ["V1: sin caso", "audio con pico -0.2 dBFS"], "como_arreglarlo": "GUIONISTA: V5 titulo_capitulo"}
        a, _, msg = vg.politica_version(d, antiguo(), [], 0)
        self.assertEqual(a, "reintentar"); self.assertIn("ANTIGUA", msg)
        a, d2, _ = vg.politica_version(d, antiguo(), [], 2)
        self.assertEqual(a, "ok"); self.assertEqual(d2["motivos"], ["audio con pico -0.2 dBFS"])   # lo demás NO se relaja

    def test_antiguo_solo_v_y_el_modelo_insiste_no_se_escribe(self):
        d = {"aprobado": False, "nota": 79, "motivos": ["V2 sin pregunta"]}
        self.assertEqual(vg.politica_version(d, antiguo(), [], 2)[0], "omitir")

    def test_antiguo_sin_v_pasa(self):
        self.assertEqual(vg.politica_version({"aprobado": False, "nota": 80, "motivos": ["LUFS -11"]}, antiguo(), [], 0)[0], "ok")


def escribir(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    json.dump(datos, open(ruta, "w", encoding="utf-8"))


class Reevaluar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cola = os.path.join(self.tmp, "cola")
        rechazo = {"aprobado": False, "nota": 79, "motivos": ["V1: sin caso_id", "V5: falta titulo_capitulo"], "fecha": "2026-12-01T09:12:09Z", "revisor": "Calidad (API)"}
        self.piezas = {
            "544_jambo_a": (antiguo(), "2026-12-01T16:30:00+01:00", rechazo),                                  # candidata
            "547_jambo_b": (antiguo(), "2026-12-02T12:40:00+01:00", rechazo),                                  # candidata
            "540_jambo_c": (antiguo(), "2026-11-30T12:00:00+01:00", rechazo),                                  # hora pasada
            "541_jambo_d": (antiguo(), "2026-12-02T12:40:00+01:00", {**rechazo, "motivos": ["LUFS -11"]}),    # rechazo real, no V
            "542_jambo_e": (antiguo(), "2026-12-02T12:40:00+01:00", {**rechazo, "aprobado": True, "nota": 92}),  # aprobada
            "558_jambo_f": ({**antiguo(), "_generado": "2026-12-01T06:11:09Z"}, "2026-12-02T12:40:00+01:00", rechazo),  # v7: V valen
            "559_jambo_g": (antiguo(), "2026-12-02T12:40:00+01:00", {**rechazo, "aprobado_por": "dueño"}),      # visto bueno del dueño
        }
        for pid, (g, cuando, cal) in self.piezas.items():
            escribir(os.path.join(self.cola, pid, "guion.json"), g)
            escribir(os.path.join(self.cola, pid, "post.json"), {"tipo": "reel", "cuando": cuando, "renderizado": "2026-12-01T09:10:21+00:00"})
            escribir(os.path.join(self.cola, pid, "calidad.json"), cal)
        self.ahora = vg._fecha("2026-12-01T10:00:00Z")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_candidatas(self):
        self.assertEqual([p for p, _ in vg.candidatas_reevaluar(self.ahora, self.cola)], ["544_jambo_a", "547_jambo_b"])

    def test_aplicar_solo_borra_calidad_json(self):
        antes = {p: open(os.path.join(self.cola, p, "post.json")).read() for p in self.piezas}
        self.assertEqual(vg.reevaluar(False, self.ahora, self.cola), [])
        self.assertTrue(os.path.exists(os.path.join(self.cola, "544_jambo_a", "calidad.json")))
        self.assertEqual(vg.reevaluar(True, self.ahora, self.cola), ["544_jambo_a", "547_jambo_b"])
        for p in self.piezas:
            self.assertEqual(open(os.path.join(self.cola, p, "post.json")).read(), antes[p])   # `cuando` y demás intactos
            self.assertEqual(os.path.exists(os.path.join(self.cola, p, "calidad.json")), p not in ("544_jambo_a", "547_jambo_b"), p)

    def test_calidad_las_ve_pendientes_aunque_no_se_borre(self):
        viejo = ca.COLA
        ca.COLA = self.cola
        try:
            for pid in self.piezas:   # video_externo para que cuenten como renderizadas
                p = os.path.join(self.cola, pid, "post.json"); d = json.load(open(p)); d["video_externo"] = "https://x/y.mp4"; escribir(p, d)
            pend, al_dia, _ = ca.piezas_pendientes()
        finally:
            ca.COLA = viejo
        self.assertIn("544_jambo_a", pend); self.assertIn("547_jambo_b", pend)
        for pid in ("541_jambo_d", "558_jambo_f", "559_jambo_g", "542_jambo_e"):
            self.assertNotIn(pid, pend, pid)


class ContextoCalidad(unittest.TestCase):
    def test_bloques_por_version(self):
        viejo = ca.COLA
        d = tempfile.mkdtemp(); ca.COLA = d
        try:
            escribir(os.path.join(d, "544_jambo_a", "guion.json"), antiguo())
            post = {"tipo": "reel"}
            t = ca._bloque_version("544_jambo_a", post, antiguo(), None)
            self.assertIn("ANTIGUO", t); self.assertIn("NO SE APLICAN", t); self.assertIn("pico ≤ −1 dBFS", t)
            nuevo = {**antiguo(), "_generado": "2026-12-01T06:11:09Z"}
            t = ca._bloque_version("544_jambo_a", post, nuevo, None)
            self.assertIn("v7", t); self.assertIn("BLOQUEANTES", t); self.assertIn("FALTAN", t)
            self.assertEqual(ca._bloque_version("rec544_gancho", {"tipo": "recorte"}, antiguo(), None), "")
            self.assertEqual(ca._bloque_version("101_app", post, antiguo(), None), "")
            self.assertIn("VERSIÓN DE GUION", ca._sistema())
        finally:
            ca.COLA = viejo; shutil.rmtree(d)


class Montaje(unittest.TestCase):
    def test_eps_lleva_las_escenas_de_la_pregunta_y_post_cita_el_caso(self):
        g = v7(); g["_generado"] = "2026-12-01T06:11:09Z"
        escenas, prob = me.preparar(g)
        guion = me.construir_guion(g, escenas)
        eps = me.construir_eps(guion, guion["escenas"], "999_jambo_x")
        self.assertEqual([e["e"] for e in eps[0]["escenas"]].count("pregunta"), 2)
        self.assertEqual(eps[0]["capitulo"], g["capitulo"]); self.assertEqual(eps[0]["titulo_capitulo"], g["titulo_capitulo"])
        self.assertTrue(any(e.get("risa") is True for e in eps[0]["escenas"]))
        self.assertIn(g["caso_real"]["caso_id"], me.fuentes_caso(g)[0])
        self.assertIn(g["caso_real"]["resumen"], me.comprobado_caso(g))
        self.assertEqual(me.fuentes_caso({}), [])
        self.assertEqual(vg.comprobaciones_pieza(guion, eps, {"_fuentes": me.fuentes_caso(g), "avance_siguiente": "x", "comentario_fijado": "y"}), [])

    def test_pieza_v7_sin_escenas_de_pregunta_en_eps_falla(self):
        g = v7(); g["_generado"] = "2026-12-01T06:11:09Z"
        escenas, _ = me.preparar(g)
        guion = me.construir_guion(g, escenas)
        eps = me.construir_eps(guion, escenas, "999_jambo_x")   # el fallo antiguo: eps sin la pregunta
        self.assertTrue(any("V2" in m for m in vg.comprobaciones_pieza(guion, eps, {"_fuentes": me.fuentes_caso(g), "avance_siguiente": "x", "comentario_fijado": "y"})))


if __name__ == "__main__":
    unittest.main()

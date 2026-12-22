import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rehechos as RH  # noqa: E402
import recortes as R  # noqa: E402

CFG = {"umbral_se_queda_pct": 36.7, "min_vistas": 300, "formulas": {"golpe_primero": {}, "expres_directo": {}},
       "cola_risa_s": 1.3, "duracion_total_s": [15.0, 25.0], "tarjeta_s": 1.6}


def pieza(slug, se, vistas=900, ids=None):
    return {"slug": slug, "m": {"se_queda_pct": se, "vistas": vistas}, "ids": ids or {}}


class Seleccion(unittest.TestCase):
    def test_peor_primero_y_filtros(self):
        piezas = [pieza("558_jambo_a", 17.9), pieza("560_jambo_b", 26.8), pieza("561_jambo_c", 50.0), pieza("562_jambo_d", 20.0, vistas=100),
                  pieza("rec547_gancho0_x", 24.0), pieza("563_jambo_e", 25.0), pieza("564_jambo_f", 22.0, ids={"tiktok": RH.TIKTOK_PROMOCIONADO})]
        assets = {s + ".mp4" for s in ("558_jambo_a", "560_jambo_b", "561_jambo_c", "562_jambo_d", "rec547_gancho0_x", "564_jambo_f")}
        out = RH.elegir_flops(piezas, CFG, {"560_jambo_b": {}}, assets)
        self.assertEqual([s for s, _, _ in out], ["558_jambo_a"])   # 560 ya hecho, 561 retiene, 562 pocas vistas, rec no es episodio, 563 sin vídeo, 564 promocionado

    def test_formulas_alternan_y_el_hilo_flojo_fuerza_expres(self):
        self.assertEqual(RH.formula_para({}, CFG, True), "golpe_primero")
        self.assertEqual(RH.formula_para({"a": {"formula": "golpe_primero"}}, CFG, True), "expres_directo")
        self.assertEqual(RH.formula_para({}, CFG, False), "expres_directo")
        self.assertEqual(RH.formula_para({"a": {"formula": "expres_directo"}, "b": {"formula": "expres_directo"}}, CFG, False), "expres_directo")


class Teaser(unittest.TestCase):
    def esc(self):
        t = 0.0
        out = []
        for i, (e, giro, dur) in enumerate([("gancho", False, 3), ("gag", False, 4), ("gag", True, 4.5), ("gag", False, 4), ("remate", False, 5), ("cierre", False, 4)]):
            out.append({"idx": i, "e": e, "h": "x", "texto": "t", "risa": giro, "giro": giro, "t0": t, "t1": t + dur})
            t += dur + 0.5
        return out

    def test_teaser_es_el_giro_con_corte_limpio(self):
        esc = self.esc()
        g, ini, fin = RH.teaser_golpe(esc, 40.0, CFG)
        self.assertEqual(g, 2)
        self.assertTrue(RH.TEASER_MIN_S <= fin - ini <= RH.TEASER_MAX_S)
        self.assertLessEqual(ini, esc[2]["t0"])
        self.assertGreaterEqual(fin, esc[2]["t1"])

    def test_sin_remate_no_hay_teaser(self):
        esc = [e for e in self.esc() if e["e"] != "remate"]
        self.assertIsNone(RH.teaser_golpe(esc, 40.0, CFG))


class SinVistasYVariante(unittest.TestCase):
    def test_elige_cero_vistas_con_mp4_y_sin_rehecho_previo(self):
        datos = {"piezas": [{"slug": "581_jambo_bulo", "vistas": 0}, {"slug": "576_jambo_decimo", "vistas": 30},
                            {"slug": "500_jambo_ya_visto", "vistas": 900}, {"slug": "402_gasto_hormiga_reel", "vistas": 0},
                            {"slug": "550_jambo_hecho", "vistas": 0}, {"slug": "560_jambo_sin_mp4", "vistas": 0}]}
        assets = {"581_jambo_bulo.mp4", "576_jambo_decimo.mp4", "500_jambo_ya_visto.mp4", "402_gasto_hormiga_reel.mp4", "550_jambo_hecho.mp4"}
        r = RH.elegir_sin_vistas(datos, dict(CFG, sin_vistas={"activo": True, "max_vistas": 50}), {"550_jambo_hecho": {}}, assets)
        self.assertEqual([x[0] for x in r], ["581_jambo_bulo", "576_jambo_decimo"])

    def test_apagado(self):
        datos = {"piezas": [{"slug": "581_jambo_bulo", "vistas": 0}]}
        self.assertEqual(RH.elegir_sin_vistas(datos, dict(CFG, sin_vistas={"activo": False}), {}, {"581_jambo_bulo.mp4"}), [])

    def test_variante_determinista_y_distinta_por_episodio(self):
        self.assertEqual(RH.variante("581_jambo_a"), RH.variante("581_jambo_a"))
        self.assertNotEqual(RH.variante("581_jambo_a"), RH.variante("582_jambo_b"))
        v = RH.variante("581_jambo_a")
        self.assertTrue(1.03 <= v["zoom"] <= 1.07 and 1.02 <= v["tempo"] <= 1.04)


class Interruptor(unittest.TestCase):
    def test_publicacion_permitida_con_cfg_explicito_ignora_rehechos(self):
        self.assertFalse(R.publicacion_permitida({"activo": False}))
        self.assertTrue(R.publicacion_permitida({"activo": True}))

    def test_toca_generar_apagado(self):
        import datetime as dt
        ok, _ = RH.toca_generar(dt.datetime(2026, 12, 12, tzinfo=dt.timezone.utc), dict(CFG, activo=False, tope_dia=5, horizonte_dias=2), [])
        self.assertFalse(ok)


class RespaldoPorRetencion(unittest.TestCase):
    def test_sin_metrica_de_studio_elige_por_retencion_y_vistas(self):
        import datetime as dt
        import rehechos as H
        ahora = dt.datetime(2026, 12, 22, 15, tzinfo=dt.timezone.utc)
        viejo, nuevo = ahora - dt.timedelta(days=9), ahora - dt.timedelta(days=1)
        slugs = ["600_jambo_a", "601_jambo_b", "602_jambo_c", "603_jambo_d", "604_jambo_e", "605_jambo_f_yt"]
        pub = {s: viejo for s in slugs}; pub["603_jambo_d"] = nuevo
        piezas = [{"slug": "600_jambo_a", "m": {"ret_50": 30, "vistas": 5}}, {"slug": "601_jambo_b", "m": {"ret_50": 10, "vistas": 900}}, {"slug": "602_jambo_c", "m": {"vistas": 1}}]
        r = H.elegir_por_retencion(piezas, pub, {}, {"604_jambo_e": {}}, {s + ".mp4" for s in slugs}, ahora)
        self.assertEqual([x[0] for x in r], ["601_jambo_b", "600_jambo_a", "602_jambo_c"])


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Pruebas de la parrilla de huecos vigente (orden del dueño 10/12/2026: 08:30 Jambo · 11:30 ¿Sabías que? · 13:40 promo · 16:30 / 19:40 / 21:30 Jambo)
en montar_episodio.py, reprogramar.py y relevo.py. Lógica pura: todo en directorios temporales, sin red ni APIs.
Ejecutar:  python3 -m unittest discover -s herramientas -p 'test_parrilla_huecos.py' -v"""
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import formato_serie as FS
import montar_episodio as M
import relevo as RV
import reprogramar as RP
import voz_capacidad as VC

UTC = dt.timezone.utc
RAIZ_REAL = os.path.dirname(AQUI)
VOCES = {"rosa": "es-es-podcaster-5", "felipe": "voice_8cpbu1bdppu8", "sindy": "voice_mtya9dgnf5nm", "jambo": "voice_jsbas0g97111"}
AHORA = dt.datetime(2026, 12, 1, 15, 5, tzinfo=UTC)   # 16:05 en Madrid

REALES = list(M.HUECOS)


def setUpModule():   # la lógica de huecos se prueba con una parrilla de 5 capítulos; la real está en REALES
    M.HUECOS[:] = ["08:30", "16:30", "19:40", "21:30", "23:10"]


def tearDownModule():
    M.HUECOS[:] = REALES


def madrid_iso(dia, hhmm):
    return M.madrid_a_utc(dia, hhmm).isoformat(timespec="seconds")


def dia(n):
    return dt.date(2026, 12, 1) + dt.timedelta(days=n)


def hhmm(t):
    return M.madrid(t).strftime("%H:%M")


def guardar(ruta, obj):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(obj, f)


class Repo:
    """Raíz temporal con cola/ y publicados/ (y plan.json si se pide)."""
    def __init__(self):
        self.dir = tempfile.mkdtemp()
        self.cola = os.path.join(self.dir, "cola")
        self.pub = os.path.join(self.dir, "publicados")
        os.makedirs(self.cola)
        os.makedirs(self.pub)

    def pieza(self, pid, cuando, con_eps=True, cal=None, base="cola", **post):
        d = os.path.join(self.dir, base, pid)
        p = {"tipo": "reel", "cuando": cuando}
        p.update(post)
        guardar(os.path.join(d, "post.json"), p)
        if con_eps:
            guardar(os.path.join(d, "eps.json"), [{"slug": "x", "escenas": [{"e": "gag", "h": h, "v": "t", "t": "t"} for h in ("rosa", "felipe", "sindy", "jambo", "neo")]}])
        if cal is not None:
            guardar(os.path.join(d, "calidad.json"), cal)
        return d

    def post(self, pid):
        with open(os.path.join(self.cola, pid, "post.json"), encoding="utf-8") as f:
            return json.load(f)

    def cerrar(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class ParrillaCoherente(unittest.TestCase):
    def test_huecos_de_jambo_y_sabias_que_son_los_de_la_directiva(self):
        self.assertEqual(REALES, ["21:30"])   # 22/12/2026 tarde: 1 capítulo nuevo al día y 4 rehechos
        self.assertEqual(M.HUECOS_SABIAS_QUE, ["11:30"])
        self.assertEqual(M.HUECO_PROMO, "13:40")
        for h in ("11:30", "13:40", "12:40", "14:30"):
            self.assertNotIn(h, M.HUECOS)   # el 11:30 es del ¿Sabías que?, el 13:40 de las promos y los dos viejos ya no existen

    def test_coincide_con_la_parrilla_de_plan_json_y_respeta_100_min(self):
        with open(os.path.join(RAIZ_REAL, "equipo", "plan.json"), encoding="utf-8") as f:
            par = json.load(f)["parrilla_diaria"]
        horas = sorted(h["hora"] for h in par["huecos"])
        self.assertEqual(horas, sorted(REALES + M.HUECOS_SABIAS_QUE + [M.HUECO_PROMO]))
        mins = sorted(int(h[:2]) * 60 + int(h[3:]) for h in horas)
        for a, b in zip(mins, mins[1:]):
            self.assertGreaterEqual(b - a, par["minimo_minutos_entre_piezas_del_mismo_canal"])

    def test_huecos_de_por_formato(self):
        self.assertEqual(M.huecos_de("903_piloto_c_sabias_que_chicles"), ["11:30"])
        self.assertEqual(M.huecos_de("620_sabias_que_cajero"), ["11:30"])
        self.assertEqual(M.huecos_de("614_jambo_reventa"), M.HUECOS)
        self.assertEqual(M.huecos_de("901_piloto_a_la_multa_de_nadie"), M.HUECOS)

    def test_recortes_usa_la_misma_parrilla_de_episodios(self):
        import recortes as R
        self.assertEqual(R.CFG_DEFECTO["huecos_capitulos"], ["08:30", "11:30", "16:30", "19:40", "21:30"])
        with open(os.path.join(RAIZ_REAL, "equipo", "control", "recortes.json"), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["huecos_capitulos"], R.CFG_DEFECTO["huecos_capitulos"])


class MontajeHuecos(unittest.TestCase):
    def test_los_jambo_nunca_caen_a_las_1130_ni_a_las_1340(self):
        ocup, horas = [], []
        for _ in range(12):
            t = M.siguiente_hueco(AHORA, ocup)
            horas.append(hhmm(t))
            ocup.append(t)
        self.assertEqual(set(horas), {"08:30", "16:30", "19:40", "21:30", "23:10"})
        self.assertEqual(horas[:4], ["19:40", "21:30", "23:10", "08:30"])   # 22/12/2026: 5 capítulos al día

    def test_jambo_no_cae_a_las_1130_aunque_haya_un_sabias_que_en_cola_a_esa_hora(self):
        sabias = M.madrid_a_utc(dia(1), "11:30").astimezone(UTC)
        ocup = [sabias]
        horas = []
        for _ in range(8):
            t = M.siguiente_hueco(AHORA, ocup)
            self.assertNotEqual(hhmm(t), "11:30")
            horas.append(t)
            ocup.append(t)
        self.assertTrue(all(abs((a - sabias).total_seconds()) >= 100 * 60 for a in horas))

    def test_sabias_que_va_siempre_a_las_1130_y_uno_por_dia(self):
        ocup, ts = [], []
        for _ in range(3):
            t = M.siguiente_hueco(AHORA, ocup, huecos=M.huecos_de("620_sabias_que_x"))
            ts.append(t)
            ocup.append(t)
        self.assertEqual([hhmm(t) for t in ts], ["11:30"] * 3)
        self.assertEqual([M.madrid(t).date() for t in ts], [dia(1), dia(2), dia(3)])   # hoy 11:30 ya pasó

    def test_un_jambo_a_las_0830_no_empuja_al_sabias_que_de_las_1130(self):
        # 08:30 y 11:30 distan 180 min (> 100): conviven el mismo día
        ocup = [M.madrid_a_utc(dia(1), "08:30").astimezone(UTC)]
        t = M.siguiente_hueco(AHORA, ocup, huecos=M.HUECOS_SABIAS_QUE)
        self.assertEqual((M.madrid(t).date(), hhmm(t)), (dia(1), "11:30"))


class ReprogramarHuecos(unittest.TestCase):
    def setUp(self):
        os.environ["REPARTO_ELEVEN_CONFIG"] = "/no/existe.json"
        self.addCleanup(os.environ.pop, "REPARTO_ELEVEN_CONFIG", None)
        self.r = Repo()
        self.addCleanup(self.r.cerrar)
        self.cfg = RP.leer_config(os.path.join(self.r.dir, "no_existe.json"))

    def plan(self, ahora=AHORA):
        piezas = RP.leer_piezas(self.r.cola)
        return {x["pieza"]: x["a"] for x in RP.planificar(piezas, ahora, self.cfg, {}, VOCES, occ=RP.ocupacion(piezas, self.r.pub))}

    def test_jambo_solo_a_huecos_de_jambo_y_sabias_que_solo_a_las_1130(self):
        for i in range(6):   # episodios pasados sin vídeo
            self.r.pieza(f"54{i}_jambo_a{i}", madrid_iso(dia(-1), "08:30"), _espera_voz="gemini: x")
        self.r.pieza("550_sabias_que_cajero", madrid_iso(dia(-1), "11:30"))
        c = self.plan()
        self.assertEqual(len(c), 7)
        for pid, t in c.items():
            if "sabias_que" in pid:
                self.assertEqual(hhmm(t), "11:30")
            else:
                self.assertIn(hhmm(t), M.HUECOS)

    def test_sabias_que_pasado_va_a_las_1130_y_el_jambo_no_le_quita_ese_hueco(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "08:30"))
        self.r.pieza("550_sabias_que_x", madrid_iso(dia(-1), "11:30"))
        c = self.plan()
        self.assertEqual((M.madrid(c["550_sabias_que_x"]).date(), hhmm(c["550_sabias_que_x"])), (dia(1), "11:30"))
        self.assertEqual((M.madrid(c["540_jambo_a"]).date(), hhmm(c["540_jambo_a"])), (dia(0), "19:40"))

    def test_sabias_que_no_queda_empujado_un_dia_por_un_jambo_que_se_mueve_lejos(self):
        # el Jambo (más antiguo) se va hasta el 21:30 del día 2 porque todo lo anterior está ocupado; el ¿Sabías que? (posterior en el tiempo)
        # debe seguir yendo al 11:30 del día 2 y no al del día 3 (el orden relativo se conserva solo dentro de cada formato)
        for d, h in [(0, "19:40"), (0, "21:30"), (0, "23:10"), (1, "08:30"), (1, "16:30"), (1, "19:40")]:
            self.r.pieza(f"6{d}{h[:2]}_jambo_fija", madrid_iso(dia(d), h), video_externo="https://x/v.mp4", cal={"aprobado": True, "nota": 95})
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "08:30"))
        self.r.pieza("550_sabias_que_x", madrid_iso(dia(-1), "21:30"))
        c = self.plan()
        self.assertEqual((M.madrid(c["540_jambo_a"]).date(), hhmm(c["540_jambo_a"])), (dia(1), "21:30"))
        self.assertEqual((M.madrid(c["550_sabias_que_x"]).date(), hhmm(c["550_sabias_que_x"])), (dia(1), "11:30"))

    def test_un_sabias_que_movido_lejos_no_empuja_a_los_jambo(self):
        for d in (1, 2, 3):   # los 11:30 de los días 2, 3 y 4 están ocupados por otros ¿Sabías que?
            self.r.pieza(f"6{d}_sabias_que_fija", madrid_iso(dia(d), "11:30"), video_externo="https://x/v.mp4", cal={"aprobado": True, "nota": 95})
        self.r.pieza("550_sabias_que_x", madrid_iso(dia(-1), "11:30"))
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "21:30"))
        c = self.plan()
        self.assertEqual((M.madrid(c["550_sabias_que_x"]).date(), hhmm(c["550_sabias_que_x"])), (dia(4), "11:30"))
        self.assertEqual((M.madrid(c["540_jambo_a"]).date(), hhmm(c["540_jambo_a"])), (dia(0), "19:40"))

    def test_un_sabias_que_a_las_1130_a_mas_de_2h_no_se_mueve(self):
        ahora = M.madrid_a_utc(dia(1), "08:00").astimezone(UTC)   # 3,5 h antes
        self.r.pieza("550_sabias_que_x", madrid_iso(dia(1), "11:30"))
        self.assertEqual(self.plan(ahora), {})

    def test_piezas_aprobadas_con_video_y_hora_fijada_no_se_tocan_ni_con_la_hora_encima(self):
        """Forma de 901/902/903 (aprobadas por el dueño, con vídeo): aunque su hora esté pasada o a < 2 h, el reprogramador no las mueve."""
        ap = {"aprobado": True, "nota": 100, "aprobado_por": "dueño"}
        self.r.pieza("901_piloto_a_la_multa_de_nadie", madrid_iso(dia(0), "16:30"), cal={**ap, "aprobado": False, "caducado": "x"}, renderizado="2026-12-01T10:00:00+00:00")
        self.r.pieza("902_piloto_b_la_derrama", madrid_iso(dia(0), "16:30"), cal=ap, video_externo="https://x/902.mp4")
        self.r.pieza("903_piloto_c_sabias_que_chicles", madrid_iso(dia(0), "11:30"), cal={**ap, "aprobado": False, "caducado": "x"}, renderizado="2026-12-01T10:00:00+00:00")
        self.assertEqual(self.plan(), {})

    def test_escenario_real_solo_se_mueve_lo_que_corresponde(self):
        """Mezcla de la cola real del 11/12: una aprobada fuera de parrilla (14:30), una sin vídeo a punto de pasar y una sin vídeo lejana."""
        self.r.pieza("594_jambo_horas_extra", madrid_iso(dia(0), "14:30"), video_externo="https://x/v.mp4", cal={"aprobado": True, "nota": 95})
        self.r.pieza("595_jambo_sin_video_pasada", madrid_iso(dia(0), "08:30"))
        self.r.pieza("596_jambo_sin_video_lejana", madrid_iso(dia(2), "16:30"))
        c = self.plan()
        self.assertEqual(set(c), {"595_jambo_sin_video_pasada"})
        self.assertIn(hhmm(c["595_jambo_sin_video_pasada"]), M.HUECOS)
        self.assertGreaterEqual((c["595_jambo_sin_video_pasada"] - AHORA).total_seconds(), 180 * 60)


class RelevoSabiasQue(unittest.TestCase):
    """relevo.py contra una raíz temporal (plan.json propio con la parrilla vigente)."""
    HUECOS_PLAN = ["08:30", "11:30", "13:40", "16:30", "19:40", "21:30"]

    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.cerrar)
        guardar(os.path.join(self.r.dir, "equipo", "plan.json"),
                {"parrilla_diaria": {"huecos": [{"hora": h} for h in self.HUECOS_PLAN], "maximo_por_canal_y_dia": 6}})
        self.raiz0 = RV.RAIZ
        RV.RAIZ = self.r.dir
        self.addCleanup(lambda: setattr(RV, "RAIZ", self.raiz0))

    def aprobada(self, pid, cuando, **extra):
        self.r.pieza(pid, cuando, cal={"aprobado": True, "nota": 95}, video_externo="https://x/v.mp4", **extra)

    def cubrir(self, ahora, *excepto):
        """Publica en publicados/ una pieza por cada hueco de hoy ya vencido o a punto, salvo los indicados (para aislar el hueco que se prueba)."""
        hoy = ahora.astimezone(RV.MADRID).date()
        for i, h in enumerate(self.HUECOS_PLAN):
            if h in excepto:
                continue
            t = M.madrid_a_utc(hoy, h)
            guardar(os.path.join(self.r.pub, f"p{i}_jambo", "resultado.json"), {"publicado": (t - dt.timedelta(minutes=2)).astimezone(UTC).isoformat()})
            guardar(os.path.join(self.r.pub, f"p{i}_jambo", "post.json"), {"tipo": "reel", "cuando": t.isoformat()})

    def cambios(self, ahora):
        return {os.path.basename(c): (nuevo, hueco.strftime("%H:%M")) for c, nuevo, hueco in RV.planificar(ahora)}

    def test_el_1130_vacio_lo_ocupa_el_sabias_que_aprobado_y_no_el_jambo(self):
        ahora = M.madrid_a_utc(dia(1), "10:40").astimezone(UTC)
        self.cubrir(ahora, "11:30", "13:40", "16:30", "19:40", "21:30")
        self.aprobada("610_jambo_tarde", madrid_iso(dia(1), "16:30"))                   # el Jambo sale antes en el calendario...
        self.aprobada("620_sabias_que_cajero", madrid_iso(dia(2), "11:30"))              # ...pero el hueco es del ¿Sabías que?
        c = self.cambios(ahora)
        self.assertIn("620_sabias_que_cajero", c)
        self.assertNotIn("610_jambo_tarde", c)
        self.assertEqual(c["620_sabias_que_cajero"][1], "11:30")
        self.assertEqual(hhmm(c["620_sabias_que_cajero"][0]), "11:30")

    def test_el_1130_sin_sabias_que_lo_ocupa_el_siguiente_jambo_aprobado(self):
        ahora = M.madrid_a_utc(dia(1), "10:40").astimezone(UTC)
        self.cubrir(ahora, "11:30", "13:40", "16:30", "19:40", "21:30")
        self.aprobada("610_jambo_tarde", madrid_iso(dia(1), "16:30"))
        self.aprobada("611_jambo_noche", madrid_iso(dia(1), "21:30"))
        c = self.cambios(ahora)
        self.assertEqual(list(c), ["610_jambo_tarde"])                                   # el relevo de siempre, intacto
        self.assertEqual(c["610_jambo_tarde"][1], "11:30")

    def test_un_sabias_que_aprobado_no_rellena_otros_huecos(self):
        ahora = M.madrid_a_utc(dia(1), "13:00").astimezone(UTC)                          # hueco de las 13:40 a 40 min
        self.cubrir(ahora, "13:40", "16:30", "19:40", "21:30")
        self.aprobada("620_sabias_que_cajero", madrid_iso(dia(2), "11:30"))
        self.assertEqual(self.cambios(ahora), {})
        self.aprobada("610_jambo_tarde", madrid_iso(dia(1), "16:30"))                    # con un Jambo aprobado sí se rellena
        self.assertEqual(list(self.cambios(ahora)), ["610_jambo_tarde"])

    def test_no_se_adelanta_un_segundo_sabias_que_si_hoy_ya_salio_uno(self):
        ahora = M.madrid_a_utc(dia(1), "10:40").astimezone(UTC)
        self.cubrir(ahora, "13:40", "16:30", "19:40", "21:30")                          # 11:30 «cubierto» por... nada: quitamos su pieza abajo
        shutil.rmtree(os.path.join(self.r.pub, "p1_jambo"))
        t = M.madrid_a_utc(dia(1), "09:00")
        guardar(os.path.join(self.r.pub, "700_sabias_que_viejo", "resultado.json"), {"publicado": t.astimezone(UTC).isoformat()})
        guardar(os.path.join(self.r.pub, "700_sabias_que_viejo", "post.json"), {"tipo": "reel", "cuando": t.isoformat()})
        self.aprobada("620_sabias_que_cajero", madrid_iso(dia(2), "11:30"))
        self.aprobada("610_jambo_tarde", madrid_iso(dia(1), "16:30"))
        c = self.cambios(ahora)
        self.assertNotIn("620_sabias_que_cajero", c)
        self.assertEqual(list(c), ["610_jambo_tarde"])                                   # el Jambo cubre el hueco como respaldo


if __name__ == "__main__":
    unittest.main()

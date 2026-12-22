#!/usr/bin/env python3
"""Pruebas de reprogramar.py, voz_capacidad.py y de la regla R9/R12 del Controlador (1/12/2026). Lógica pura: sin red, sin Gemini, sin ElevenLabs,
sin Anthropic, sin tocar el repo (todo en directorios temporales).
Ejecutar:  python3 -m unittest discover -s herramientas -p 'test_reprogramar.py' -v"""
import datetime as dt
import json
import os
import shutil
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import controlador as C
import montar_episodio as M
import reprogramar as RP
import voz_capacidad as VC

UTC = dt.timezone.utc
VOCES = {"rosa": "es-es-podcaster-5", "felipe": "voice_8cpbu1bdppu8", "sindy": "voice_mtya9dgnf5nm", "jambo": "voice_jsbas0g97111", "conchaqueton": "voice_g8r7hbsck4cp"}
DIA_GASTO = "2026-12-01"
AHORA = dt.datetime(2026, 12, 1, 15, 5, tzinfo=UTC)   # 16:05 en Madrid; el reinicio de cuota es el 2/12 a las 08:00 UTC

REALES = list(M.HUECOS)


def setUpModule():   # la lógica de huecos se prueba con una parrilla de 5 capítulos; la real está en REALES
    M.HUECOS[:] = ["08:30", "16:30", "19:40", "21:30", "23:10"]


def tearDownModule():
    M.HUECOS[:] = REALES


def gasto(k1=0, k2=0, k3=0, fecha=DIA_GASTO, sin_voz_23=True):
    sv = ["voice_8cpbu1bdppu8", "voice_jsbas0g97111", "voice_mtya9dgnf5nm"] if sin_voz_23 else []
    return {"fecha": fecha, "claves": {"1": {"peticiones": k1}, "2": {"peticiones": k2, "sin_voz": sv}, "3": {"peticiones": k3, "sin_voz": sv}}}


def madrid_iso(dia, hhmm):
    return M.madrid_a_utc(dia, hhmm).isoformat(timespec="seconds")


def eps(personajes=("rosa", "felipe", "sindy", "jambo", "neo")):
    return [{"slug": "x", "escenas": [{"e": "gag", "h": h, "v": "texto", "t": "texto"} for h in personajes]}]


def guardar(ruta, obj):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(obj, f)


class Repo:
    """cola/ y publicados/ temporales."""
    def __init__(self):
        self.dir = tempfile.mkdtemp()
        self.cola = os.path.join(self.dir, "cola")
        self.pub = os.path.join(self.dir, "publicados")
        os.makedirs(self.cola)
        os.makedirs(self.pub)

    def pieza(self, pid, cuando, con_eps=True, cal=None, base="cola", **post):
        d = os.path.join(self.dir, base, pid)
        os.makedirs(d, exist_ok=True)
        p = {"tipo": "reel", "cuando": cuando}
        p.update(post)
        guardar(os.path.join(d, "post.json"), p)
        if con_eps:
            guardar(os.path.join(d, "eps.json"), eps())
        if cal is not None:
            guardar(os.path.join(d, "calidad.json"), cal)
        return d

    def post(self, pid):
        with open(os.path.join(self.cola, pid, "post.json"), encoding="utf-8") as f:
            return json.load(f)

    def cerrar(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def dia(n):
    return dt.date(2026, 12, 1) + dt.timedelta(days=n)


class Capacidad(unittest.TestCase):
    def test_voces_disenadas_solo_en_clave_1(self):
        cl = VC.cargar_claves(gasto(), AHORA)
        cap = VC.capaces(cl, VOCES)
        self.assertEqual(cap["felipe"], {1})
        self.assertEqual(cap["conchaqueton"], {1})   # aunque gemini_gasto.json aún no haya aprendido que 2 y 3 no la sirven
        self.assertEqual(cap["rosa"], {1, 2, 3})

    def test_dia_viejo_reinicia_peticiones_pero_no_las_limitaciones(self):
        cl = VC.cargar_claves(gasto(20, 20, 20, fecha="2026-11-30"), AHORA)
        self.assertEqual([cl[h]["libres_hoy"] for h in (1, 2, 3)], [20, 20, 20])
        self.assertTrue(cl[2]["sin_voz"])

    def test_agotada_o_invalida_hoy_cuenta_cero_pero_manana_completa(self):
        g = gasto(5)
        g["claves"]["1"]["agotada"] = True
        cl = VC.cargar_claves(g, AHORA)
        self.assertEqual(cl[1]["libres_hoy"], 0)
        manana = AHORA + dt.timedelta(days=1)
        self.assertEqual(VC.capacidad_hasta(cl, AHORA, manana)[1], VC.CUOTA_DIA)

    def test_sin_contador_no_se_limita_nada(self):
        plan = VC.PlanVoz(AHORA, claves=VC.cargar_claves({}, AHORA), voces=VOCES)
        self.assertFalse(plan.activo)
        self.assertTrue(plan.admite("a", AHORA, {"felipe": 99}))
        self.assertEqual(plan.violaciones(), set())

    def test_hall_una_clave_para_las_disenadas(self):
        cl = VC.cargar_claves(gasto(10, 0, 0), AHORA)   # clave 1: 10 libres; 2 y 3 agotadas hoy: 20 cada una... (peticiones 0 = 20 libres)
        cap = VC.capacidad_hasta(cl, AHORA, AHORA)
        cv = VC.capaces(cl, VOCES)
        self.assertTrue(VC.cabe({"felipe": 10}, cap, cv))
        self.assertFalse(VC.cabe({"felipe": 6, "sindy": 5}, cap, cv))          # 11 peticiones de voz diseñada, solo 10 en la clave 1
        self.assertTrue(VC.cabe({"felipe": 5, "sindy": 5, "rosa": 30}, cap, cv))   # Rosa va a las otras claves

    def test_episodios_posibles_hoy_y_manana(self):
        cl = VC.cargar_claves(gasto(8, 0, 0), AHORA)
        self.assertEqual(VC.episodios_posibles(cl, VOCES, {1: 12, 2: 20, 3: 20}), 4)    # 3 voces diseñadas por episodio: 12 / 3
        self.assertEqual(VC.episodios_posibles(cl, VOCES, {1: 0, 2: 20, 3: 20}), 0)

    def test_resumen_para_panel_y_estado(self):
        r = VC.resumen(AHORA, gasto(20, 20, 19), VOCES, items=[("a", AHORA + dt.timedelta(hours=30), {"felipe": 1})])
        self.assertTrue(r["disponible"])
        self.assertEqual(r["hoy"]["peticiones_libres"], 1)
        self.assertEqual(r["hoy"]["episodios"], 0)
        self.assertEqual(r["manana"]["episodios"], 6)
        self.assertEqual(r["reinicio_utc"], "2026-12-02 08:00 UTC")
        md = "\n".join(VC.lineas_md(r))
        self.assertIn("Hoy", md)
        self.assertIn("Mañana", md)
        self.assertIn("clave 1: 0", md)
        self.assertEqual(VC.lineas_md({"disponible": False, "motivo": "x"}), ["- (sin datos: x)"])

    def test_coste_por_pieza(self):
        cl = VC.cargar_claves(gasto(), AHORA)
        ps = ["rosa", "felipe", "sindy", "jambo"]
        self.assertEqual(VC.coste_pieza(ps, None, VOCES, cl), {p: 1.0 for p in ps})
        self.assertEqual(VC.coste_pieza(ps, None, VOCES, cl, tiene_video=True), {})
        self.assertEqual(VC.coste_pieza(ps, None, VOCES, cl, listas=True), {})
        self.assertEqual(VC.coste_pieza(ps, "neo: sin saldo de ElevenLabs", VOCES, cl), {})
        un = VC.coste_pieza(ps, "gemini: faltan 1 de 9 réplicas del reparto", VOCES, cl)
        self.assertEqual(len(un), 1)                     # una réplica que falta = como mucho una petición...
        self.assertNotIn("rosa", un)                     # ...y por prudencia a una voz restringida (diseñada), no a Rosa

    def test_plan_voz_acumulado_y_admite(self):
        cl = VC.cargar_claves(gasto(14, 0, 0), AHORA)    # 6 peticiones de voz diseñada hoy
        plan = VC.PlanVoz(AHORA, cl, VOCES)
        trio = {"felipe": 1, "sindy": 1, "jambo": 1}
        t = AHORA + dt.timedelta(hours=5)
        plan.anadir("a", t, trio)
        plan.anadir("b", t + dt.timedelta(hours=2), trio)
        self.assertEqual(plan.violaciones(), set())
        plan.anadir("c", t + dt.timedelta(hours=4), trio)    # 9 > 6 antes del reinicio de cuota
        self.assertEqual(plan.violaciones(), {"c"})
        # c no cabe antes del reinicio (08:00 UTC del día 2 + 2 h de margen) pero sí después
        self.assertFalse(plan.admite("c", AHORA + dt.timedelta(hours=9), trio))
        self.assertTrue(plan.admite("c", dt.datetime(2026, 12, 2, 11, 0, tzinfo=UTC), trio))
        # lo que ya estaba fuera de capacidad no impide colocar a otro en un sitio válido
        self.assertTrue(plan.admite("d", dt.datetime(2026, 12, 2, 15, 0, tzinfo=UTC), {"rosa": 1}))


class Planificar(unittest.TestCase):
    def setUp(self):
        # estas pruebas miden la cuota de Gemini: sin el reparto de ElevenLabs (04/12/2026), que el fichero real tiene activo
        os.environ["REPARTO_ELEVEN_CONFIG"] = "/no/existe.json"
        self.addCleanup(os.environ.pop, "REPARTO_ELEVEN_CONFIG", None)
        self.r = Repo()
        self.addCleanup(self.r.cerrar)
        self.cfg = RP.leer_config(os.path.join(self.r.dir, "no_existe.json"))
        self.cl = VC.cargar_claves(gasto(), AHORA)

    def plan(self, ahora=AHORA, claves=None, **kw):
        piezas = RP.leer_piezas(self.r.cola)
        return RP.planificar(piezas, ahora, self.cfg, self.cl if claves is None else claves, VOCES, occ=RP.ocupacion(piezas, self.r.pub), **kw)

    def test_espera_voz_con_hora_pasada_se_mueve_al_siguiente_hueco_libre_y_no_se_expira(self):
        # el caso 540: esperaba voz, su hora (14:30 de ayer) pasó hace > 12 h
        self.r.pieza("540_jambo_x", madrid_iso(dia(-1), "14:30"), _espera_voz="gemini: faltan 1 de 9 réplicas del reparto", _espera_voz_primera="2026-11-29T20:56:00+00:00")
        c = self.plan(claves={})   # sin contador de voz: solo manda el hueco
        self.assertEqual(len(c), 1)
        self.assertGreaterEqual((c[0]["a"] - AHORA).total_seconds(), 180 * 60)
        self.assertEqual(M.madrid(c[0]["a"]).strftime("%H:%M"), "19:40")   # 16:05 + 3 h = 19:05 -> primer hueco: 19:40 de hoy
        self.assertEqual(M.madrid(c[0]["a"]).date(), dia(0))
        self.assertIn("pasó hace", c[0]["motivo"])

    def test_respeta_separacion_con_capitulos_y_recortes_y_orden_relativo(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "14:30"), _espera_voz="gemini: x")
        self.r.pieza("543_jambo_b", madrid_iso(dia(-1), "21:30"), _espera_voz="gemini: x")
        self.r.pieza("544_jambo_c", madrid_iso(dia(0), "19:40"))                       # ocupa el 19:40 de hoy
        self.r.pieza("rec541_gancho0_x", madrid_iso(dia(0), "21:05"), con_eps=False, tipo="recorte")   # a 25 min de 21:30: no vale para un capítulo
        c = {x["pieza"]: x["a"] for x in self.plan(claves={})}
        self.assertEqual(M.madrid(c["540_jambo_a"]).strftime("%d %H:%M"), "01 23:10")   # 22/12/2026: 5 capítulos al día, con hueco a las 23:10   # 21:30 de hoy cae a 25 min de un recorte; 19:40 está ocupado; el 11:30 es del ¿Sabías que? y el 13:40 de las promos
        self.assertGreater(c["543_jambo_b"], c["540_jambo_a"])                          # orden relativo: 543 sigue detrás de 540
        fija = RP.fecha(self.r.post("544_jambo_c")["cuando"])
        for t in c.values():
            self.assertGreaterEqual(abs((t - fija).total_seconds()), 100 * 60)

    def test_hueco_libre_tope_diario_de_capitulos(self):
        occ = {f"p{i}": (M.madrid_a_utc(dia(3), h).astimezone(UTC), False) for i, h in enumerate(["09:00", "11:00", "13:00", "15:00", "17:00", "19:00"])}
        self.assertFalse(RP.hueco_libre(M.madrid_a_utc(dia(3), "21:30").astimezone(UTC), occ, self.cfg))   # ya hay 6 ese día
        self.assertTrue(RP.hueco_libre(M.madrid_a_utc(dia(4), "08:30").astimezone(UTC), occ, self.cfg))
        occ["rec"] = (M.madrid_a_utc(dia(4), "08:10").astimezone(UTC), True)
        self.assertFalse(RP.hueco_libre(M.madrid_a_utc(dia(4), "08:30").astimezone(UTC), occ, self.cfg))   # recorte a 20 min < 40

    def test_a_menos_de_2h_se_mueve_a_mas_de_2h_no(self):
        self.r.pieza("550_jambo_a", (AHORA + dt.timedelta(minutes=90)).isoformat())
        self.r.pieza("551_jambo_b", (AHORA + dt.timedelta(minutes=150)).isoformat())
        self.assertEqual([x["pieza"] for x in self.plan(claves={})], ["550_jambo_a"])

    def test_no_toca_lo_que_no_debe(self):
        pasada = madrid_iso(dia(-1), "12:40")
        self.r.pieza("601_jambo_aprobada", pasada, cal={"aprobado": True, "nota": 91})
        self.r.pieza("602_jambo_dueno", pasada, cal={"aprobado_por": "dueño"})
        self.r.pieza("603_jambo_rechazada", pasada, cal={"aprobado": False, "nota": 70})
        self.r.pieza("604_jambo_con_video", pasada, video_externo="https://x/v.mp4")
        self.r.pieza("605_jambo_render_roto", pasada, _intentos_render=3)
        self.r.pieza("606_promo_app", pasada, con_eps=False)
        self.r.pieza("rec607_gancho", pasada, con_eps=False, tipo="recorte")
        self.assertEqual(self.plan(claves={}), [])

    def test_capacidad_de_voz_reequilibra_dentro_del_horizonte(self):
        # clave 1 agotada hoy: el episodio de esta tarde no puede tener sus voces diseñadas antes de salir; mañana tras el reinicio sí
        cl = VC.cargar_claves(gasto(20, 20, 20), AHORA)
        self.r.pieza("554_jambo_a", madrid_iso(dia(0), "19:40"), _espera_voz="gemini: faltan 1 de 9 réplicas del reparto")
        c = self.plan(claves=cl)
        self.assertEqual(len(c), 1)
        self.assertTrue(c[0]["voz_verificada"])
        self.assertGreater(c[0]["a"], dt.datetime(2026, 12, 2, 10, 0, tzinfo=UTC))   # tras el reinicio (08:00 UTC) + 2 h de margen
        self.assertIn("capacidad de voz", c[0]["motivo"])

    def test_con_cuota_suficiente_no_se_mueve_nada(self):
        self.r.pieza("554_jambo_a", madrid_iso(dia(0), "21:30"), _espera_voz="gemini: faltan 1 de 9 réplicas del reparto")
        self.assertEqual(self.plan(claves=VC.cargar_claves(gasto(0, 0, 0), AHORA)), [])

    def test_mas_episodios_que_voz_se_reparten_sin_pasarse_de_la_cuota(self):
        # 6 episodios sin voz en 2 días con 10 peticiones de voz diseñada hoy + 20 mañana (3 por episodio): caben 3 hoy... y el resto, tras el reinicio
        cl = VC.cargar_claves(gasto(10, 0, 0), AHORA)
        horas = [(0, "19:40"), (0, "21:30"), (1, "08:30"), (1, "16:30"), (1, "19:40"), (1, "21:30"), (2, "08:30"), (2, "16:30")]
        for i, (d, h) in enumerate(horas):
            self.r.pieza(f"{560 + i}_jambo_p", madrid_iso(dia(d), h))
        piezas = RP.leer_piezas(self.r.cola)
        c = RP.planificar(piezas, AHORA, self.cfg, cl, VOCES, occ=RP.ocupacion(piezas, self.r.pub))
        nuevo = {x["pieza"]: x["a"] for x in c}
        plan = VC.PlanVoz(AHORA, cl, VOCES, self.cfg["margen_voz_h"])
        for p in piezas:
            pid = p["pid"]
            t = nuevo.get(pid) or RP.fecha(p["post"]["cuando"])
            plan.anadir(pid, t, RP.demanda_de(p, VOCES, cl, set(), self.cfg))
        # lo que se haya movido ya cabe; y nadie se movió a un hueco ocupado
        self.assertTrue(all(x["pieza"] not in plan.violaciones() for x in c))
        horas_nuevas = sorted(nuevo.values())
        self.assertTrue(all(b - a >= dt.timedelta(minutes=100) for a, b in zip(horas_nuevas, horas_nuevas[1:])))

    def test_antiguedad_maxima_expira_solo_lo_muy_viejo(self):
        p = {"cuando": madrid_iso(dia(-1), "12:40"), "_cuando_original": madrid_iso(dia(-5), "12:40")}
        self.assertIn("5.", RP.expira_por_antiguedad("540_jambo_a", p, {}, True, AHORA, self.cfg) or "")
        p["_cuando_original"] = madrid_iso(dia(-2), "12:40")
        self.assertIsNone(RP.expira_por_antiguedad("540_jambo_a", p, {}, True, AHORA, self.cfg))
        self.assertIsNone(RP.expira_por_antiguedad("606_promo", {"cuando": madrid_iso(dia(-9), "12:40")}, {}, False, AHORA, self.cfg))

    def test_aplicar_escribe_cuando_original_y_registro_acotado(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "14:30"), _espera_voz="gemini: x")
        c = self.plan(claves={})
        reg = os.path.join(self.r.dir, "reprogramaciones.json")
        RP.aplicar(c, AHORA, self.r.cola, reg, self.cfg)
        p = self.r.post("540_jambo_a")
        self.assertEqual(p["_cuando_original"], madrid_iso(dia(-1), "14:30"))
        self.assertEqual(p["_reprogramado"]["veces"], 1)
        self.assertEqual(RP.fecha(p["cuando"]), c[0]["a"])
        # segunda vez: el original no se pisa y las veces suben; el registro nunca pasa del máximo
        c2 = [{"pieza": "540_jambo_a", "de": c[0]["a"], "a": c[0]["a"] + dt.timedelta(days=1), "motivo": "otra", "voz_verificada": False}]
        for _ in range(70):
            RP.aplicar(c2, AHORA, self.r.cola, reg, self.cfg)
        p = self.r.post("540_jambo_a")
        self.assertEqual(p["_cuando_original"], madrid_iso(dia(-1), "14:30"))
        self.assertEqual(p["_reprogramado"]["veces"], 71)
        with open(reg, encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)["registro"]), self.cfg["registro_max"])

    def test_interruptor_apagado(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "14:30"))
        piezas = RP.leer_piezas(self.r.cola)
        self.assertEqual(RP.planificar(piezas, AHORA, {**self.cfg, "activo": False}, {}, VOCES, occ={}), [])

    def test_casos_540_y_543_con_la_cola_de_aquel_momento(self):
        """Datos reales del 1/12 04:49 UTC (antes de que R9 los borrase): 540 (14:30 del 30/11, espera voz) y 543 (21:30 del 30/11, espera voz)
        con la cola de aquel momento y la cuota de aquel día (claves 1 y 2 agotadas, la 3 con 17)."""
        ahora = dt.datetime(2026, 12, 1, 4, 49, tzinfo=UTC)
        d = dt.date(2026, 11, 30)
        self.r.pieza("540_jambo_suscripcion_gimnasio", madrid_iso(d, "14:30"), _espera_voz="gemini sin cuota hoy: faltan 1 de 9 réplicas", _espera_voz_primera="2026-11-29T20:56:21+00:00")
        self.r.pieza("543_jambo_suscripciones_fantasma", madrid_iso(d, "21:30"), _espera_voz="gemini: faltan 6 de 7 réplicas", _espera_voz_primera="2026-11-30T10:26:15+00:00")
        for i, (dd, h) in enumerate([(1, "08:30"), (1, "16:30"), (1, "19:40"), (1, "21:30"), (2, "08:30"), (2, "16:30"), (2, "19:40"), (2, "21:30")]):
            self.r.pieza(f"{546 + i}_jambo_otro", madrid_iso(d + dt.timedelta(days=dd), h), video_externo="https://x/v.mp4")
        cl = VC.cargar_claves(gasto(20, 20, 17, fecha="2026-11-30"), ahora)
        piezas = RP.leer_piezas(self.r.cola)
        c = {x["pieza"]: x for x in RP.planificar(piezas, ahora, self.cfg, cl, VOCES, occ=RP.ocupacion(piezas, self.r.pub))}
        self.assertEqual(set(c), {"540_jambo_suscripcion_gimnasio", "543_jambo_suscripciones_fantasma"})
        a540, a543 = c["540_jambo_suscripcion_gimnasio"]["a"], c["543_jambo_suscripciones_fantasma"]["a"]
        self.assertGreaterEqual(a540, ahora + dt.timedelta(hours=3))
        self.assertLess(a540, a543)                                      # su orden relativo se conserva
        ocupados = [RP.fecha(self.r.post(p["pid"])["cuando"]) for p in piezas if p["pid"] not in c]
        for t in (a540, a543):
            self.assertTrue(all(abs((t - o).total_seconds()) >= 100 * 60 for o in ocupados))
        # y R9 ya no los borra: ni a las 12 h ni a las 16 h
        for h in (13, 17):
            ctx = C.Ctx(False, dt.datetime(2026, 11, 30, 12, 30, tzinfo=UTC) + dt.timedelta(hours=h + 1), {})
            viejo = C.COLA
            C.COLA = self.r.cola
            try:
                self.assertEqual([x["pieza"] for x in C.expirar(ctx) if x["pieza"].startswith(("540", "543"))], [])
            finally:
                C.COLA = viejo


class ControladorR9(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.cerrar)
        self.cola0 = C.COLA
        C.COLA = self.r.cola
        self.addCleanup(lambda: setattr(C, "COLA", self.cola0))

    def expiradas(self, ahora=AHORA):
        return {x["pieza"]: x["motivo"] for x in C.expirar(C.Ctx(False, ahora, {}))}

    def test_espera_de_voz_con_hora_pasada_ya_no_expira(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "14:30"), _espera_voz="gemini: faltan 1 de 9 réplicas")
        self.r.pieza("541_jambo_b", madrid_iso(dia(-1), "14:30"))   # sin vídeo, sin marca de espera
        self.assertEqual(self.expiradas(), {})

    def test_expira_por_motivos_reales(self):
        self.r.pieza("540_jambo_viejo", madrid_iso(dia(-1), "14:30"), _cuando_original=madrid_iso(dia(-6), "14:30"))
        self.r.pieza("541_jambo_render_roto", madrid_iso(dia(-1), "14:30"), _intentos_render=3)
        self.r.pieza("542_jambo_rechazada", madrid_iso(dia(-1), "14:30"), cal={"aprobado": False, "nota": 80})
        self.r.pieza("543_jambo_nueva", madrid_iso(dia(-1), "14:30"))
        e = self.expiradas()
        self.assertEqual(set(e), {"540_jambo_viejo", "541_jambo_render_roto", "542_jambo_rechazada"})
        self.assertIn("días", e["540_jambo_viejo"])

    def test_nunca_borra_aprobadas_ni_visto_bueno_del_dueno(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-9), "14:30"), cal={"aprobado": True}, _cuando_original=madrid_iso(dia(-9), "14:30"))
        self.r.pieza("541_jambo_b", madrid_iso(dia(-9), "14:30"), cal={"aprobado": False, "aprobado_por": "dueño"})
        self.assertEqual(self.expiradas(), {})

    def test_promos_sin_eps_conservan_la_regla_antigua_de_rechazo(self):
        self.r.pieza("709_promo", madrid_iso(dia(-1), "14:30"), con_eps=False, cal={"aprobado": False, "nota": 70})
        self.assertIn("709_promo", self.expiradas())

    def test_reprogramar_del_controlador_en_dry_run_no_escribe(self):
        self.r.pieza("540_jambo_a", madrid_iso(dia(-1), "14:30"), _espera_voz="gemini: x")
        with open(os.path.join(self.r.cola, "540_jambo_a", "post.json"), encoding="utf-8") as f:
            antes = f.read()
        ctx = C.Ctx(False, AHORA, {})
        cambios, hechos, _ = C.reprogramar(ctx)
        self.assertTrue(cambios)
        self.assertEqual(hechos, [])
        with open(os.path.join(self.r.cola, "540_jambo_a", "post.json"), encoding="utf-8") as f:
            self.assertEqual(antes, f.read())
        self.assertEqual(ctx.acciones[0]["regla"], "R12")

    def test_estado_md_muestra_reprogramadas_y_capacidad(self):
        est = {"hora_utc": "x", "semaforo": "VERDE", "reserva": {"estado": "OK", "aprobadas": 3}, "atascos": [], "acciones": [], "historial": [],
               "expiradas": [], "espera_voz": [], "sin_solucion_auto": [],
               "reprogramadas": [{"hora": "h", "pieza": "540_jambo_a", "de": "a", "a": "b", "motivo": "espera voz"}],
               "capacidad_voz": VC.resumen(AHORA, gasto(0, 0, 0), VOCES)}
        md = C.markdown(est)
        self.assertIn("## Reprogramadas", md)
        self.assertIn("540_jambo_a", md)
        self.assertIn("## Capacidad de voz de Gemini", md)
        self.assertIn("Mañana", md)


class Montaje(unittest.TestCase):
    def test_siguiente_hueco_sin_aceptar_es_el_de_siempre(self):
        ahora = dt.datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
        self.assertEqual(M.siguiente_hueco(ahora, []), M.siguiente_hueco(ahora, [], None))

    def test_siguiente_hueco_con_aceptar_salta_los_que_no_caben(self):
        ahora = dt.datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
        primero = M.siguiente_hueco(ahora, [])
        t = M.siguiente_hueco(ahora, [], lambda x: x > primero)
        self.assertGreater(t, primero)

    def test_si_nada_cabe_en_dias_voz_se_usa_el_primer_hueco_libre(self):
        ahora = dt.datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
        self.assertEqual(M.siguiente_hueco(ahora, [], lambda x: False), M.siguiente_hueco(ahora, []))

    def test_montaje_respeta_la_capacidad_de_voz(self):
        ahora = dt.datetime(2026, 12, 1, 9, 0, tzinfo=UTC)   # 10:00 Madrid; el reinicio de cuota fue a las 08:00 UTC del mismo día
        cl = VC.cargar_claves(gasto(14, 0, 0), ahora)       # 6 peticiones de voz diseñada hoy
        plan = VC.PlanVoz(ahora, cl, VOCES)
        trio = {"felipe": 1, "sindy": 1, "jambo": 1}
        horas = []
        ocup = []
        for k in range(4):
            t = M.siguiente_hueco(ahora, ocup, lambda x, k=k: plan.admite(f"n{k}", x, trio))
            plan.anadir(f"n{k}", t, trio)
            ocup.append(t)
            horas.append(t)
        self.assertEqual(plan.violaciones(), set())
        # el tercero y el cuarto (9 y 12 peticiones) no caben antes del reinicio siguiente (mañana 08:00 UTC + 2 h)
        self.assertGreaterEqual(horas[2], dt.datetime(2026, 12, 2, 10, 0, tzinfo=UTC))


if __name__ == "__main__":
    unittest.main()

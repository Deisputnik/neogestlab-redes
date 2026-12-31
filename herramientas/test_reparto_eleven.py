"""Pruebas del reparto de ElevenLabs como voz principal (04/12/2026): interruptor, decisión por capítulo, ajustes por emoción, texto del Pintas, saldo estimado. Sin red."""
import datetime as dt, json, os, subprocess, sys, tempfile, unittest
from unittest import mock

HERR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERR)
import reparto_eleven as RE
import voz_capacidad as VC
import episodios_pendientes as EP

UTC = dt.timezone.utc
CFG = {"activo": True, "hasta": "2027-01-04", "voces": {"rosa": {"id": "R"}, "felipe": {"id": "F"}, "sindy": {"id": "S"}, "jambo": {"id": "J"}, "conchaqueton": {"id": "C"}}}
EP_OK = {"slug": "900_x", "moraleja": "No fíes", "escenas": [
    {"e": "gancho", "h": "felipe", "v": "Lo vi en un vídeo.", "emo": "chulea"},
    {"e": "gag", "h": "jambo", "v": "Vendo balizas, colega. Dame algo.", "emo": "susurra"},
    {"e": "remate", "h": "neo", "v": "Dato: ochenta euros."}]}


class Interruptor(unittest.TestCase):
    def test_activo_fecha_y_forzar(self):
        self.assertTrue(RE.activo(CFG, dt.datetime(2026, 12, 5, tzinfo=UTC), forzar=False))
        self.assertFalse(RE.activo({**CFG, "activo": False}, dt.datetime(2026, 12, 5, tzinfo=UTC), forzar=False))
        self.assertFalse(RE.activo(CFG, dt.datetime(2027, 1, 5, tzinfo=UTC), forzar=False))   # pasada la fecha `hasta`
        self.assertTrue(RE.activo({**CFG, "activo": False}, dt.datetime(2026, 12, 5, tzinfo=UTC), forzar=True))   # prueba real de un capítulo
        self.assertFalse(RE.activo({"activo": True}, forzar=True))   # sin voces elegidas no hay reparto

    def test_config_real_tiene_las_seis_voces_elegidas(self):
        c = RE.config()
        self.assertEqual({k: v["id"] for k, v in c["voces"].items()}, {
            "rosa": "CAUZuxZlJAKTgeXNvW7T", "felipe": "9ZO1spxvhrxOOrY16KSJ", "sindy": "lK0ONLTrmcFYJ2Of0rej",
            "jambo": "xHfmrlMkHQXHx8NGLGLE", "conchaqueton": "M9RTtrzRACmbUzsEMq8p",
            "padre": "nMvZRihyU408YNgNXHuX",   # 10/12/2026: el padre de Rosa (Gaspar)
            "inspector": "iQXWnPwmu2KxbSS9c8R6"})   # 19/12/2026: el vecino Inspector (Toribio)


class Ajustes(unittest.TestCase):
    def test_emo_a_ajustes_dentro_de_rango(self):
        for emo in list(RE.POR_EMO) + ["rara", None]:
            for q in RE.PERSONAJES:
                a = RE.ajustes_voz(q, emo)
                self.assertTrue(0 <= a["stability"] <= 1 and 0 <= a["style"] <= 1)
                self.assertTrue(0.7 <= a["speed"] <= 1.2)
        self.assertLess(RE.ajustes_voz("rosa", "grita")["stability"], RE.ajustes_voz("rosa", "seco")["stability"])
        self.assertGreater(RE.ajustes_voz("rosa", "grita")["speed"], RE.ajustes_voz("rosa", "cansado")["speed"])
        self.assertEqual(RE.ajustes_voz("rosa", "inventada"), RE.ajustes_voz("rosa", "normal"))

    def test_el_pintas_es_lento_y_arrastrado(self):
        # 10/12/2026: estafador con labia (ya no «colocado y cansino»): fluido, pero con tope de velocidad y más expresivo que antes.
        for emo in RE.POR_EMO:
            self.assertLessEqual(RE.ajustes_voz("jambo", emo)["speed"], 1.12)   # 14/12/2026: más ágil (antes 0,94, «demasiado lenta»)
            self.assertGreaterEqual(RE.ajustes_voz("jambo", emo)["speed"], 0.98)
            # 19/12/2026 (dueño: «que se entienda más», misma voz): dicción estable (stability ≥ 0,40) y style moderado (≤ 0,45)
            self.assertGreaterEqual(RE.ajustes_voz("jambo", emo)["stability"], 0.40)
            self.assertLessEqual(RE.ajustes_voz("jambo", emo)["style"], 0.45)

    def test_neogest_se_pronuncia_en_espanol(self):
        self.assertEqual(RE.pronunciar_marca("Esto es de Neogest Lab."), "Esto es de Neojést Lab.")
        self.assertEqual(RE.pronunciar_marca("Neo dice hola"), "Neo dice hola")


class Texto(unittest.TestCase):
    def test_voz_nueva_del_nene_solo_si_la_cuenta_la_ve(self):
        cfg = {**CFG, "voces": {**CFG["voces"], "jambo": {"id": "J", "nueva": "N"}}}
        cl = RE.claras_de(EP_OK)
        with mock.patch.dict(os.environ, {"ELEVEN_VOZ_NUEVA": ""}):
            self.assertEqual(RE.voice_spec("jambo", EP_OK["escenas"][1], cfg, cl)["voiceId"], "J")
        escena = {"h": "jambo", "v": "Dame algo, por mis hijos.", "emo": "normal"}
        with mock.patch.dict(os.environ, {"ELEVEN_VOZ_NUEVA": "N"}):
            s = RE.voice_spec("jambo", escena, cfg, cl)
        self.assertEqual((s["voiceId"], s["model"]), ("N", RE.NENE_BASES[RE.NENE_OPCION]["modelo"]))
        self.assertNotIn("break", s["text"])
        self.assertNotIn("miz", s["text"])

    def test_el_nene_cambia_con_rosa_delante_sin_cambiar_palabras(self):
        for op in RE.NENE_BASES:
            for emo in list(RE.NENE_CALLE) + ["rara", None]:
                e = {"h": "jambo", "v": "Y tú, aquí conmigo. Sublime.", "emo": emo}
                calle, rosa = RE.voz_nene(e, e["v"], False, op), RE.voz_nene(e, e["v"], True, op)
                self.assertNotEqual(calle, rosa)
                self.assertGreater(rosa["stability"], calle["stability"])
                self.assertLess(rosa["speed"], calle["speed"])
                for v in (calle, rosa):
                    limpio = __import__("re").sub(r"\[[^\]]*\]", "", v["text"])
                    self.assertEqual(len(limpio.split()), len(e["v"].split()))
        ep = {"escenas": [{"h": "jambo", "v": "a"}, {"h": "rosa", "v": "b"}, {"h": "jambo", "v": "c", "cast": ["jambo", "felipe"]}]}
        self.assertEqual([RE.con_rosa(ep, 0), RE.con_rosa(ep, 2)], [True, False])
        self.assertFalse(RE.con_rosa({"escenas": [{"h": "jambo", "v": "a"}]}, 0))

    def test_ceceo_solo_en_el_pintas_y_display_intacto(self):
        cl = RE.claras_de(EP_OK)
        j = RE.voice_spec("jambo", EP_OK["escenas"][1], CFG, cl)
        self.assertIn("z", j["text"].lower().replace("balizaz", "balizaz"))
        self.assertTrue(j["text"].startswith("Vendo balizaz"))   # s -> z
        self.assertEqual(j["display"], "Vendo balizas, colega. Dame algo.")   # subtítulos y control: el guion
        self.assertEqual(j["voiceId"], "J")
        f = RE.voice_spec("felipe", EP_OK["escenas"][0], CFG, cl)
        self.assertEqual(f["text"], "Lo vi en un vídeo.")
        self.assertEqual((f["provider"], f["model"], f["speaker"]), ("elevenlabs", RE.MODELO, "felipe"))

    def test_coste_incluye_neo_y_cubiertos(self):
        self.assertGreater(RE.coste_capitulo(EP_OK, CFG), 60)
        self.assertTrue(RE.cubiertos(EP_OK, CFG))
        otro = {"escenas": [{"h": "cliente", "v": "Hola."}]}
        self.assertFalse(RE.cubiertos(otro, CFG))


class Decision(unittest.TestCase):
    def d(self, post=None, activa=True, **k):
        return RE.decidir(post or {}, EP_OK, activa, c=CFG, puede=k.pop("puede", lambda c: True), **k)

    def test_capitulo_nuevo_va_con_eleven_y_se_fija(self):
        self.assertEqual(self.d()[::2], ("eleven", True))

    def test_gemini_ya_empezado_se_termina_con_gemini(self):
        self.assertEqual(self.d(replicas_gemini=3)[::2], ("gemini", True))
        self.assertEqual(self.d(voces_gemini=True)[::2], ("gemini", True))

    def test_espera_de_cuota_de_gemini_pasa_entero_a_eleven(self):
        espera = {"_reparto_voz": "gemini", "_espera_voz": "gemini: faltan 5 de 7 réplicas del reparto (2 ya aprobadas y guardadas)"}
        self.assertEqual(self.d(espera, replicas_gemini=2)[::2], ("eleven", True))
        self.assertEqual(self.d({"_espera_voz": "gemini sin cuota"}, replicas_gemini=3)[::2], ("eleven", True))
        # con las voces de Gemini ya completas, o sin saldo, o apagado: sigue en Gemini
        self.assertEqual(self.d(espera, voces_gemini=True)[0], "gemini")
        self.assertEqual(self.d(espera, replicas_gemini=2, puede=lambda c: False)[0], "gemini")
        self.assertEqual(self.d(espera, activa=False, replicas_gemini=2)[0], "gemini")

    def test_apagado_o_sin_saldo_vuelve_a_gemini_sin_fijar(self):
        self.assertEqual(self.d(activa=False)[::2], ("gemini", False))
        self.assertEqual(self.d(puede=lambda c: False)[::2], ("gemini", False))

    def test_personaje_sin_voz_no_se_mezcla(self):
        ep = {"escenas": [{"h": "cliente", "v": "Hola."}]}
        self.assertEqual(RE.decidir({}, ep, True, c=CFG, puede=lambda c: True)[::2], ("gemini", False))

    def test_fijado_no_cambia_salvo_interruptor_apagado(self):
        self.assertEqual(self.d({"_reparto_voz": "eleven"})[0], "eleven")
        self.assertEqual(self.d({"_reparto_voz": "gemini"}, replicas_gemini=0)[0], "gemini")
        self.assertEqual(self.d({"_reparto_voz": "eleven"}, activa=False)[0], "gemini")   # apagado: un capítulo aún sin vídeo vuelve a Gemini


class Saldo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def test_estado_ciclo_partida_y_gasto(self):
        ciclo = {"dia_renovacion": 14, "ciclos": {"2026-11-14": {"total_plan": 39756, "partida": {"ciclo": "2026-11-14", "gastado_en_cuenta": 17458}}}}
        e = RE.estado_ciclo(dt.datetime(2026, 12, 5, 0, 0, tzinfo=UTC), ciclo, {"ciclo": "2026-11-14", "audicion": 1812, "episodios": 700})
        self.assertEqual((e["ciclo"], e["usados"], e["restante"]), ("2026-11-14", 17458 + 1812 + 700, 39756 - 17458 - 1812 - 700))
        self.assertAlmostEqual(e["dias"], 9, places=1)
        # ciclo nuevo sin partida: se supone que empieza en 0 (solo planificación)
        n = RE.estado_ciclo(dt.datetime(2026, 12, 15, tzinfo=UTC), {"dia_renovacion": 14, "ciclos": {"2026-12-14": {"total_plan": 121000}}}, {"ciclo": "2026-11-14", "episodios": 5})
        self.assertEqual((n["ciclo"], n["restante"]), ("2026-12-14", 121000))

    def test_previsto_reparte_por_hora_y_respeta_lo_fijado(self):
        est = {"restante": 1500, "dias": 5, "total": 39756, "usados": 0, "fuente": "x", "ciclo": "c"}
        c = RE.coste_capitulo(EP_OK, CFG)
        piezas = [{"pid": f"90{i}_jambo", "post": {"cuando": f"2026-12-0{5 + i}T10:00:00+01:00"}, "eps": [EP_OK]} for i in range(3)]
        piezas[2]["post"]["_reparto_voz"] = "gemini"
        p = RE.previsto(piezas, dt.datetime(2026, 12, 5, tzinfo=UTC), True, CFG, est)
        self.assertEqual(p, {"900_jambo": "eleven", "901_jambo": "eleven" if 2 * c <= 1500 else "gemini", "902_jambo": "gemini"})
        self.assertEqual(RE.previsto(piezas, dt.datetime(2026, 12, 5, tzinfo=UTC), False, CFG, est), {x["pid"]: "gemini" for x in piezas})

    def test_capacidad_de_voz_no_cuenta_los_de_eleven(self):
        voces = {"rosa": "es-es-podcaster-5", "felipe": "voice_x", "jambo": "voice_y"}
        claves = {1: {"libres_hoy": 20, "invalida": False, "sin_voz": set()}}
        self.assertEqual(VC.coste_pieza(["rosa", "felipe"], None, voces, claves, reparto="eleven"), {})
        self.assertEqual(sum(VC.coste_pieza(["rosa", "felipe"], None, voces, claves).values()), 2.0)


class PendientesEspera(unittest.TestCase):
    def test_espera_de_gemini_se_reintenta_si_eleven_puede(self):
        os.environ["ELEVEN_PRINCIPAL_FORZAR"] = "1"
        try:
            self.assertTrue(EP.eleven_reparto_posible({"_espera_voz": "gemini sin cuota hoy: faltan 5 de 5 réplicas del reparto (0 ya guardadas)"}, lambda: True))
            self.assertTrue(EP.eleven_reparto_posible({"_espera_voz": "gemini: faltan 2 de 5 réplicas del reparto (3 ya aprobadas y guardadas)"}, lambda: True))
            self.assertTrue(EP.eleven_reparto_posible({"_reparto_voz": "gemini", "_espera_voz": "gemini x"}, lambda: True))
            self.assertFalse(EP.eleven_reparto_posible({"_espera_voz": "neo sin saldo"}, lambda: True))
            self.assertFalse(EP.eleven_reparto_posible({"_espera_voz": "gemini x"}, lambda: False))
        finally:
            del os.environ["ELEVEN_PRINCIPAL_FORZAR"]


if __name__ == "__main__":
    unittest.main()

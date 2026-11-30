#!/usr/bin/env python3
"""Pruebas de las varias claves de Gemini (30/11/2026). Sin red, sin Gemini ni ElevenLabs: urlopen va simulado.
Ejecutar:  cd herramientas && python3 -m unittest test_gemini_claves -v"""
import contextlib, datetime as dt, io, json, os, shutil, sys, tempfile, unittest, urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_claves as GC

K1, K2, K3 = "AIzaSyFAKE_primera_clave_0000000000001", "AIzaSyFAKE_segunda_clave_0000000000002", "AIzaSyFAKE_tercera_clave_000000000003"
HOY = dt.datetime(2026, 11, 30, 18, 0, tzinfo=dt.timezone.utc)
MANANA = HOY + dt.timedelta(days=1)


def pres(*ks):
    return [(i + 1, k) for i, k in enumerate(ks)]


class Claves(unittest.TestCase):
    def test_orden_y_ausentes(self):
        env = {"GEMINI_API_KEY": K1, "GEMINI_API_KEY_2": "", "GEMINI_API_KEY_3": "  ", "GEMINI_API_KEY_4": K3, "OTRA": "x"}
        self.assertEqual(GC.leer_claves(env), [(1, K1), (4, K3)])
        self.assertEqual(GC.leer_claves({}), [])

    def test_hasta_diez_y_sin_repetidas(self):
        env = {n: f"clave{i}" for i, n in enumerate(GC.NOMBRES, 1)}
        self.assertEqual(len(GC.leer_claves(env)), 10)
        self.assertEqual(GC.leer_claves({"GEMINI_API_KEY": K1, "GEMINI_API_KEY_2": K1, "GEMINI_API_KEY_3": K2}), [(1, K1), (3, K2)])

    def test_solo_clave_2(self):
        self.assertEqual(GC.leer_claves({"GEMINI_API_KEY_2": K2}), [(2, K2)])

    def test_redactar(self):
        t = GC.redactar(f"fallo con {K1} y ?key={K2}&x=1 y AIzaSyOTRAclaveQueNoEstaEnElEntorno1234", pres(K1, K2))
        for k in (K1, K2, "AIzaSyOTRA"):
            self.assertNotIn(k, t)


class Estado(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.f = os.path.join(self.d, "gemini_gasto.json")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def escribir(self, datos):
        json.dump(datos, open(self.f, "w"))

    def test_formato_antiguo_es_el_hueco_1(self):
        self.escribir({"fecha": GC.dia_cuota(HOY), "peticiones": 20, "agotado": False})
        e = GC.cargar(self.f, pres(K1), HOY)
        self.assertEqual(e["claves"]["1"]["peticiones"], 20)
        self.assertEqual(GC.disponibles(e, pres(K1)), [])           # 20/20: sin cuota
        self.assertEqual(e["nuevas"], [])                           # la clave de siempre no es «nueva»
        self.assertFalse(GC.hay_cuota(e, pres(K1)))

    def test_formato_antiguo_agotado_y_clave_nueva(self):
        self.escribir({"fecha": GC.dia_cuota(HOY), "peticiones": 5, "agotado": True, "agotado_en": "2026-11-30T10:00:00+00:00"})
        e1 = GC.cargar(self.f, pres(K1), HOY)
        self.assertFalse(GC.hay_cuota(e1, pres(K1)))
        e2 = GC.cargar(self.f, pres(K1, K2), HOY)                   # el dueño añade la clave 2
        self.assertEqual(GC.disponibles(e2, pres(K1, K2)), [2])
        self.assertEqual(e2["nuevas"], [2])
        GC.guardar(e2, pres(K1, K2), self.f, HOY)                   # tras guardar ya no es nueva
        self.assertEqual(GC.cargar(self.f, pres(K1, K2), HOY)["nuevas"], [])

    def test_formato_antiguo_de_otro_dia_se_reinicia(self):
        self.escribir({"fecha": "2026-11-29", "peticiones": 20, "agotado": True})
        e = GC.cargar(self.f, pres(K1), HOY)
        self.assertEqual(GC.disponibles(e, pres(K1)), [1])
        self.assertEqual(GC.peticiones_libres(e, pres(K1)), 20)

    def test_fichero_ausente_o_roto(self):
        self.assertEqual(GC.disponibles(GC.cargar(self.f, pres(K1, K2), HOY), pres(K1, K2)), [1, 2])
        open(self.f, "w").write("{no json")
        self.assertEqual(GC.disponibles(GC.cargar(self.f, pres(K1), HOY), pres(K1)), [1])

    def test_guardar_compatible_y_sin_claves(self):
        e = GC.cargar(self.f, pres(K1, K2), HOY)
        GC.registrar(e, 1, peticiones=20, agotada=True, ahora=HOY); GC.registrar(e, 2, peticiones=3, ahora=HOY)
        out = GC.guardar(e, pres(K1, K2), self.f, HOY)
        txt = open(self.f).read()
        for k in (K1, K2):
            self.assertNotIn(k, txt)
        d = json.loads(txt)
        self.assertEqual((d["fecha"], d["peticiones"], d["agotado"]), (GC.dia_cuota(HOY), 23, False))   # campos del formato antiguo
        self.assertEqual(d["claves"]["1"]["agotada"], True); self.assertEqual(d["claves"]["2"]["peticiones"], 3)
        self.assertEqual(len(d["claves"]["1"]["huella"]), 6)
        self.assertEqual(out["agotado"], False)

    def test_todas_agotadas_marca_agotado_compat(self):
        e = GC.cargar(self.f, pres(K1, K2), HOY)
        GC.registrar(e, 1, agotada=True, ahora=HOY); GC.registrar(e, 2, agotada=True, ahora=HOY)
        d = GC.guardar(e, pres(K1, K2), self.f, HOY)
        self.assertTrue(d["agotado"]); self.assertIn("agotado_en", d)
        self.assertFalse(GC.hay_cuota(GC.cargar(self.f, pres(K1, K2), HOY), pres(K1, K2)))

    def test_clave_cambiada_en_un_hueco_reinicia_ese_hueco(self):
        e = GC.cargar(self.f, pres(K1, K2), HOY); GC.registrar(e, 2, peticiones=20, agotada=True, ahora=HOY); GC.guardar(e, pres(K1, K2), self.f, HOY)
        self.assertEqual(GC.disponibles(GC.cargar(self.f, pres(K1, K2), HOY), pres(K1, K2)), [1])
        e3 = GC.cargar(self.f, pres(K1, K3), HOY)                   # otra clave en el hueco 2
        self.assertEqual(GC.disponibles(e3, pres(K1, K3)), [1, 2]); self.assertEqual(e3["nuevas"], [2])

    def test_dia_nuevo_reinicia_agotadas_pero_no_la_huella(self):
        e = GC.cargar(self.f, pres(K1), HOY); GC.registrar(e, 1, peticiones=20, agotada=True, invalida=True, ahora=HOY); GC.guardar(e, pres(K1), self.f, HOY)
        m = GC.cargar(self.f, pres(K1), MANANA)
        self.assertEqual(GC.disponibles(m, pres(K1)), [1]); self.assertEqual(m["nuevas"], [])

    def test_invalida_no_cuenta_y_todas_invalidas(self):
        e = GC.cargar(self.f, pres(K1, K2), HOY)
        GC.registrar(e, 1, invalida=True, ahora=HOY)
        self.assertEqual(GC.disponibles(e, pres(K1, K2)), [2]); self.assertFalse(GC.todas_invalidas(e, pres(K1, K2)))
        GC.registrar(e, 2, invalida=True, ahora=HOY)
        self.assertTrue(GC.todas_invalidas(e, pres(K1, K2))); self.assertFalse(GC.hay_cuota(e, pres(K1, K2)))

    def test_mezcla_de_contadores_del_render(self):
        import aplicar_claves_render as ar
        a = {"fecha": "2026-11-30", "peticiones": 10, "agotado": False, "claves": {"1": {"peticiones": 10, "huella": "aaaaaa"}}}
        b = {"fecha": "2026-11-30", "peticiones": 24, "agotado": False, "claves": {"1": {"peticiones": 20, "agotada": True, "huella": "aaaaaa"},
                                                                                   "2": {"peticiones": 4, "huella": "bbbbbb"}}}
        m = ar.mezclar_contador(a, b)
        self.assertEqual(m["claves"]["1"]["peticiones"], 20); self.assertTrue(m["claves"]["1"]["agotada"]); self.assertEqual(m["claves"]["2"]["peticiones"], 4)
        viejo = {"fecha": "2026-11-30", "peticiones": 3, "agotado": False}   # un contador del formato antiguo se mezcla sin romper
        self.assertEqual(ar.mezclar_contador(viejo, b)["claves"]["2"]["peticiones"], 4)

    def test_gasto_hoy_compat_en_voces_para_cola(self):
        import voces_para_cola as v
        self.escribir({"fecha": v.dia_cuota(), "peticiones": 7, "agotado": False})
        gc_old = (GC.GASTO, v.GASTO); GC.GASTO = v.GASTO = self.f
        env = dict(os.environ); os.environ["GEMINI_API_KEY"] = K1
        for n in GC.NOMBRES[1:]:
            os.environ.pop(n, None)
        try:
            g = v.gasto_hoy()
        finally:
            GC.GASTO, v.GASTO = gc_old; os.environ.clear(); os.environ.update(env)
        self.assertEqual((g["peticiones"], g["agotado"]), (7, False))


class Errores(unittest.TestCase):
    def test_clasificar(self):
        c = GC.clasificar_error
        self.assertEqual(c(429, "Quota exceeded ... GenerateRequestsPerDayPerProjectPerModel-FreeTier"), "cuota_dia")
        self.assertEqual(c(429, "Quota exceeded ... GenerateRequestsPerMinutePerProjectPerModel"), "cuota_minuto")
        self.assertEqual(c(400, "API key not valid. Please pass a valid API key. API_KEY_INVALID"), "invalida")
        self.assertEqual(c(401, "x"), "invalida")
        self.assertEqual(c(403, "Your API key was reported as leaked"), "invalida")
        self.assertEqual(c(403, "Permission denied on voice voice_abc"), "voz")
        self.assertEqual(c(404, "Voice voice_abc not found"), "voz")
        self.assertEqual(c(400, "Invalid voice id"), "voz")
        self.assertEqual(c(503, "overloaded"), "temporal")
        self.assertEqual(c(400, "otra cosa"), "otro")


# ------------------------------------------------------------------------------------------- rotación con urlopen simulado
class Resp:
    def __init__(self, cuerpo):
        self.b = json.dumps(cuerpo).encode()

    def read(self):
        return self.b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def audio_ok():
    import base64
    return Resp({"candidates": [{"content": {"parts": [{"inlineData": {"data": base64.b64encode(b"\0\0" * 4800).decode()}}]}}]})


def error(req, codigo, msg):
    return urllib.error.HTTPError(req.full_url, codigo, "x", {}, io.BytesIO(msg.encode()))


class Rotacion(unittest.TestCase):
    CUOTA = "Quota exceeded for metric GenerateRequestsPerDayPerProjectPerModel-FreeTier"

    def setUp(self):
        os.environ["GEMINI_API_KEY"] = "x"   # por si algo importa el módulo con la clave exigida
        import voces_gemini as vg
        self.vg = vg
        self.d = tempfile.mkdtemp(); self.f = os.path.join(self.d, "gasto.json")
        self.salida = os.path.join(self.d, "out"); os.makedirs(self.salida)
        self.antes = (GC.GASTO, vg.urllib.request.urlopen, vg.RITMO_TTS.esperar, GC.leer_claves)
        GC.GASTO = self.f
        vg.RITMO_TTS.esperar = lambda: None
        self.peticiones = []   # (hueco, modelo, voz)
        self.pedido = {"modelos": ["modelo-a", "modelo-b"], "voces": {}, "episodios": [{"slug": "900_x", "escenas": [{"h": "rosa", "v": "Hola, qué tal estás.", "emo": "normal"}]}]}

    def tearDown(self):
        GC.GASTO, self.vg.urllib.request.urlopen, self.vg.RITMO_TTS.esperar, GC.leer_claves = self.antes
        shutil.rmtree(self.d, ignore_errors=True)

    def correr(self, claves, comportamiento):
        """comportamiento(hueco, modelo, req) -> Resp o lanza HTTPError. Devuelve (plan, estado, salida impresa)."""
        porclave = {k: h for h, k in claves}
        GC.leer_claves = lambda env=None: list(claves)

        def urlopen(req, timeout=None):
            hueco = porclave[req.headers["X-goog-api-key"]]
            modelo = req.full_url.split("/models/")[1].split(":")[0]
            voz = json.loads(req.data)["generationConfig"]["speechConfig"]["voiceConfig"]["voice"]
            self.peticiones.append((hueco, modelo, voz))
            return comportamiento(hueco, modelo, req)
        self.vg.urllib.request.urlopen = urlopen
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.vg.generar(json.loads(json.dumps(self.pedido)), self.salida)
        plan = json.load(open(os.path.join(self.salida, "plan.json")))
        estado = json.load(open(self.f)) if os.path.exists(self.f) else {}
        return plan, estado, buf.getvalue()

    def sin_claves_en_salidas(self, salida, *ks):
        textos = [salida, open(os.path.join(self.salida, "plan.json")).read()] + ([open(self.f).read()] if os.path.exists(self.f) else [])
        for t in textos:
            for k in ks:
                self.assertNotIn(k, t)

    def test_429_en_la_1_pasa_a_la_2_con_mismo_modelo_y_voz(self):
        def comp(h, m, req):
            if h == 1:
                raise error(req, 429, self.CUOTA)
            return audio_ok()
        plan, est, out = self.correr(pres(K1, K2), comp)
        info = plan["personajes"]["rosa"]
        self.assertEqual(info["clave"], 2); self.assertTrue(info["archivo"])
        (h1, m1, v1), (h2, m2, v2) = self.peticiones[:2]
        self.assertEqual((h1, h2), (1, 2)); self.assertEqual((m1, m2, v1, v2), ("modelo-a", "modelo-a", v1, v1))   # mismo modelo, misma voz
        self.assertEqual(plan["claves"]["usadas"], {"2": 1})
        self.assertEqual(est["claves"]["2"]["peticiones"], 1)
        self.assertFalse(est["claves"]["1"].get("agotada"))   # solo el modelo-a de la 1 dio 429; el modelo-b queda sin probar
        self.sin_claves_en_salidas(out, K1, K2)

    def test_si_la_1_agota_los_dos_modelos_queda_agotada_hoy(self):
        def comp(h, m, req):
            if h == 1:
                raise error(req, 429, self.CUOTA)
            raise error(req, 429, self.CUOTA)
        plan, est, out = self.correr(pres(K1, K2), comp)
        self.assertEqual(est["claves"]["1"]["agotada"], True); self.assertEqual(est["claves"]["2"]["agotada"], True)
        self.assertTrue(est["agotado"])                       # compat: ninguna clave puede dar más
        self.assertNotIn("archivo", plan["personajes"]["rosa"]); self.assertEqual(plan["personajes"]["rosa"]["http"], 429)
        self.assertEqual({p[2] for p in self.peticiones}, {self.peticiones[0][2]})   # nunca otra voz
        self.sin_claves_en_salidas(out, K1, K2)

    def test_invalida_se_marca_y_sigue_con_las_demas(self):
        def comp(h, m, req):
            if h == 1:
                raise error(req, 400, f"API key not valid. Please pass a valid API key. (key={K1})")
            return audio_ok()
        plan, est, out = self.correr(pres(K1, K2), comp)
        self.assertEqual(plan["personajes"]["rosa"]["clave"], 2)
        self.assertTrue(est["claves"]["1"]["invalida"]); self.assertEqual(plan["claves"]["invalidas"], [1])
        self.assertFalse(est["agotado"])
        self.sin_claves_en_salidas(out, K1, K2)

    def test_todas_invalidas(self):
        def comp(h, m, req):
            raise error(req, 400, f"API key not valid {K1} {K2}")
        plan, est, out = self.correr(pres(K1, K2), comp)
        self.assertTrue(est["claves"]["1"]["invalida"] and est["claves"]["2"]["invalida"])
        self.assertTrue(GC.todas_invalidas(GC.cargar(self.f, pres(K1, K2)), pres(K1, K2)))
        self.sin_claves_en_salidas(out, K1, K2)

    def test_clave_que_no_ve_la_voz_no_cambia_de_voz(self):
        def comp(h, m, req):
            if h == 1:
                raise error(req, 429, self.CUOTA)
            raise error(req, 404, "Voice not found")
        plan, est, out = self.correr(pres(K1, K2), comp)
        self.assertEqual(len({p[2] for p in self.peticiones}), 1)             # misma voz siempre
        self.assertTrue(est["claves"]["2"]["sin_voz"]); self.assertFalse(est["claves"]["2"].get("invalida"))

    def test_una_sola_clave_como_siempre(self):
        plan, est, out = self.correr(pres(K1), lambda h, m, req: audio_ok())
        self.assertEqual(plan["personajes"]["rosa"]["clave"], 1); self.assertEqual(est["peticiones"], 1); self.assertEqual(est["claves"]["1"]["peticiones"], 1)

    def test_clave_2_sola_sin_la_1(self):
        plan, est, out = self.correr([(2, K2)], lambda h, m, req: audio_ok())
        self.assertEqual(plan["personajes"]["rosa"]["clave"], 2)

    def test_ya_agotada_hoy_no_se_pide(self):
        e = GC.cargar(self.f, pres(K1, K2), None); GC.registrar(e, 1, agotada=True); GC.guardar(e, pres(K1, K2), self.f)
        plan, est, out = self.correr(pres(K1, K2), lambda h, m, req: audio_ok())
        self.assertEqual({p[0] for p in self.peticiones}, {2})

    def test_sin_claves(self):
        GC.leer_claves = lambda env=None: []
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(self.vg.generar(self.pedido, self.salida), 1)
        self.assertEqual(self.peticiones, [])


class Pendientes(unittest.TestCase):
    def test_clave_nueva_reintenta_sin_esperar(self):
        import episodios_pendientes as ep
        d = tempfile.mkdtemp(); cwd = os.getcwd(); os.chdir(d)
        try:
            os.makedirs("cola/900_x"); json.dump({}, open("cola/900_x/eps.json", "w"))
            ahora = dt.datetime.now(dt.timezone.utc)
            json.dump({"_espera_voz": "gemini sin cuota hoy", "_espera_voz_desde": (ahora - dt.timedelta(minutes=2)).isoformat()}, open("cola/900_x/post.json", "w"))
            self.assertEqual(ep.pendientes(neo_puede=lambda: True, cuota=lambda: True, nueva=lambda: False), [])           # hay cuota pero faltan 12 min
            self.assertEqual(ep.pendientes(neo_puede=lambda: True, cuota=lambda: True, nueva=lambda: True), ["900_x"])    # clave nueva: ya
            self.assertEqual(ep.pendientes(neo_puede=lambda: True, cuota=lambda: False, nueva=lambda: True), [])          # sin cuota en ninguna: no
        finally:
            os.chdir(cwd); shutil.rmtree(d, ignore_errors=True)

    def test_hay_clave_nueva_y_queda_cuota_con_el_contador(self):
        import episodios_pendientes as ep
        d = tempfile.mkdtemp(); f = os.path.join(d, "g.json")
        gc_old, env = GC.GASTO, dict(os.environ)
        GC.GASTO = f
        try:
            for n in GC.NOMBRES:
                os.environ.pop(n, None)
            os.environ["GEMINI_API_KEY"] = K1
            hoy = GC.dia_cuota()
            json.dump({"fecha": hoy, "peticiones": 20, "agotado": True}, open(f, "w"))     # la clave 1 agotada (formato antiguo)
            self.assertFalse(ep.hay_clave_nueva())
            os.environ["GEMINI_API_KEY_2"] = K2                                            # el dueño añade la 2
            self.assertTrue(ep.hay_clave_nueva())
            # (queda_cuota_gemini añade 4 min de margen tras el reinicio: se comprueba la lógica pura)
            self.assertTrue(GC.hay_cuota(GC.cargar(f, GC.leer_claves()), GC.leer_claves()))
            os.environ.pop("GEMINI_API_KEY_2"); self.assertFalse(GC.hay_cuota(GC.cargar(f, GC.leer_claves()), GC.leer_claves()))
        finally:
            GC.GASTO = gc_old; os.environ.clear(); os.environ.update(env); shutil.rmtree(d, ignore_errors=True)


class Guionista(unittest.TestCase):
    def test_texto_rota_claves_con_el_mismo_modelo(self):
        import guionista_gemini as gm
        usadas = []

        def falso(modelo, clave, body):
            usadas.append((modelo, clave))
            if clave == K1:
                raise error_http(429, "Quota exceeded per day")
            return {"ok": True}
        antes = (gm._ROTOR, gm._llamar_un_modelo)
        gm._ROTOR = GC.Rotor(pres(K1, K2)); gm._llamar_un_modelo = falso
        try:
            self.assertEqual(gm._llamar_un_modelo_rotando("m1", {}), {"ok": True})
            self.assertEqual(usadas, [("m1", K1), ("m1", K2)])
            usadas.clear(); gm._llamar_un_modelo_rotando("m1", {})          # la 1 ya está descartada para m1: no se vuelve a probar
            self.assertEqual(usadas, [("m1", K2)])
            usadas.clear(); gm._llamar_un_modelo_rotando("m2", {})          # otro modelo: la 1 se vuelve a intentar
            self.assertEqual(usadas, [("m2", K1), ("m2", K2)])
        finally:
            gm._ROTOR, gm._llamar_un_modelo = antes

    def test_todas_agotadas_relanza_429_y_invalida_relanza_400(self):
        import guionista_gemini as gm
        antes = (gm._ROTOR, gm._llamar_un_modelo)
        try:
            gm._ROTOR = GC.Rotor(pres(K1, K2)); gm._llamar_un_modelo = lambda m, c, b: (_ for _ in ()).throw(error_http(429, f"Quota exceeded per day {c}"))
            with self.assertRaises(urllib.error.HTTPError) as cm:
                gm._llamar_un_modelo_rotando("m1", {})
            self.assertEqual(cm.exception.code, 429)
            cuerpo = cm.exception.read().decode()
            self.assertNotIn(K1, cuerpo); self.assertNotIn(K2, cuerpo)
            gm._ROTOR = GC.Rotor(pres(K1)); gm._llamar_un_modelo = lambda m, c, b: (_ for _ in ()).throw(error_http(400, f"API key not valid {c}"))
            with self.assertRaises(urllib.error.HTTPError) as cm:
                gm._llamar_un_modelo_rotando("m1", {})
            self.assertEqual(cm.exception.code, 400)
            gm._ROTOR = GC.Rotor(pres(K1)); gm._llamar_un_modelo = lambda m, c, b: (_ for _ in ()).throw(error_http(503, "saturado"))
            with self.assertRaises(urllib.error.HTTPError) as cm:           # 503: no cambia de clave, el llamador lo trata como siempre
                gm._llamar_un_modelo_rotando("m1", {})
            self.assertEqual(cm.exception.code, 503)
        finally:
            gm._ROTOR, gm._llamar_un_modelo = antes

    def test_sin_claves(self):
        import guionista_gemini as gm
        antes = gm._ROTOR
        gm._ROTOR = GC.Rotor([])
        try:
            self.assertIsNone(gm._llamar_gemini("hola"))
        finally:
            gm._ROTOR = antes


def error_http(codigo, msg):
    return urllib.error.HTTPError("https://example.invalid/x", codigo, "x", {}, io.BytesIO(msg.encode()))


if __name__ == "__main__":
    unittest.main()

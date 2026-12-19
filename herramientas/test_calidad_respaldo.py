#!/usr/bin/env python3
"""Pruebas de la Calidad de RESPALDO con Gemini (herramientas/calidad_gemini.py y su enganche en calidad_api.py).
Todo con clientes falsos: no llaman a Anthropic ni a Gemini, no usan red ni claves, escriben solo en un directorio temporal."""
import io
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
import urllib.error
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import calidad_api as ca
import calidad_gemini as R

CIERRE = "Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso"
VIDEO_OK = ({"duracion_s": 31.0, "silencios": [], "audio": {"lufs_medido": -14.2, "pico_real_medido_db": -1.4}}, [{"t": 0.5, "b64": "AAAA"}])


class ErrAnthropic(Exception):
    def __init__(self, status=None, msg=""):
        super().__init__(msg or f"status {status}")
        self.status_code = status


def err(status, msg="", nombre=None):
    e = ErrAnthropic(status, msg)
    if nombre:
        e.__class__ = type(nombre, (ErrAnthropic,), {})
    return e


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test_respaldo_")
        self.cola = os.path.join(self.tmp, "cola")
        os.makedirs(self.cola)
        self.stash = os.path.join(self.tmp, "stash")
        self._p = [mock.patch.object(ca, "COLA", self.cola), mock.patch.object(ca, "STASH", self.stash),
                   mock.patch.object(ca, "TABLON", os.path.join(self.tmp, "tablon.md")), mock.patch.object(ca, "REINTENTOS_API", 0),
                   mock.patch.object(R, "RUTA_MODO", os.path.join(self.tmp, "modo.json")),
                   mock.patch.object(R, "PAUSA_S", 0), mock.patch.object(R.time, "sleep", lambda s: None)]
        for p in self._p:
            p.start()
        self.sistema = "SISTEMA DE PRUEBA"

    def tearDown(self):
        for p in self._p:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def pieza(self, pid="810_promo_prueba", texto=None, control=None, guion=None, **post_extra):
        d = os.path.join(self.cola, pid)
        os.makedirs(d, exist_ok=True)
        post = {"tipo": "reel", "app": "Gestión Integral 7D", "app_slug": "gestion-integral-7d", "texto": texto if texto is not None else "Situación.\n" + CIERRE,
                "video_externo": "http://ejemplo.invalid/v.mp4", "renderizado": "2026-12-11T10:00:00+00:00", "motor_voz": "elevenlabs", **post_extra}
        for n, v in (("post.json", post), ("control_audio.json", control), ("guion.json", guion)):
            if v is not None:
                with open(os.path.join(d, n), "w", encoding="utf-8") as f:
                    json.dump(v, f)
        return d

    def calidad(self, pid="810_promo_prueba"):
        ruta = os.path.join(self.cola, pid, "calidad.json")
        return json.load(open(ruta, encoding="utf-8")) if os.path.exists(ruta) else None


def respuesta_gemini(**v):
    d = {"aprobado": True, "nota": 93, "motivos": [], "como_arreglarlo": "", "comentario": "Bien."}
    d.update(v)
    return {"candidates": [{"content": {"parts": [{"text": json.dumps(d)}]}, "finishReason": "STOP"}]}


def http_error(code):
    return urllib.error.HTTPError("http://x", code, "err", {}, io.BytesIO(b'{"error": {"message": "x"}}'))


class Cuenta:
    """post_fn falso de Gemini: cuenta llamadas y responde según un guion (lista de respuestas o excepciones)."""
    def __init__(self, *guion):
        self.guion, self.n, self.claves = list(guion), 0, []

    def __call__(self, modelo, clave, body):
        self.n += 1
        self.claves.append(clave)
        x = self.guion.pop(0) if len(self.guion) > 1 else self.guion[0]
        if isinstance(x, Exception):
            raise x
        return x


def cliente(post_fn, claves=((1, "k1"), (2, "k2"), (3, "k3"))):
    return R.ClienteGemini(presentes=list(claves), post_fn=post_fn, dormir=lambda s: None)


class TestActivacion(Base):
    def test_errores_permanentes(self):
        for e in (err(401), err(402), err(403), err(None, nombre="AuthenticationError"), err(None, nombre="PermissionDeniedError"),
                  err(400, "Your credit balance is too low to access the Anthropic API"), err(400, "This organization has been disabled."),
                  err(400, "invalid x-api-key")):
            self.assertTrue(R.es_error_permanente(e), repr(e))

    def test_errores_transitorios_no_activan(self):
        for e in (err(429), err(500), err(502), err(503), err(504), err(529, "overloaded_error"), err(408), err(409),
                  err(None, "timeout", nombre="APITimeoutError"), err(None, "conexión", nombre="APIConnectionError"),
                  err(400, "max_tokens too large"), ValueError("otra cosa"), RuntimeError("x")):
            self.assertFalse(R.es_error_permanente(e), repr(e))

    def test_interruptor(self):
        self.assertEqual(R.leer_modo(), "auto")                       # sin fichero
        for modo in ("off", "forzar", "auto"):
            json.dump({"modo": modo}, open(R.RUTA_MODO, "w"))
            self.assertEqual(R.leer_modo(), modo)
        json.dump({"modo": "loquesea"}, open(R.RUTA_MODO, "w"))
        self.assertEqual(R.leer_modo(), "auto")
        open(R.RUTA_MODO, "w").write("no es json")
        self.assertEqual(R.leer_modo(), "auto")
        self.assertEqual(json.load(open(os.path.join(os.path.dirname(AQUI), "equipo", "control", "calidad_respaldo.json")))["modo"] in ("auto", "forzar"), True)   # 19/12/2026: «forzar» es la decisión vigente del dueño (14/12) hasta que vuelva la API de Anthropic; nunca «off»

    def test_uso_directo(self):
        self.assertTrue(R.usa_respaldo_directo("auto", False))     # sin ANTHROPIC_API_KEY
        self.assertFalse(R.usa_respaldo_directo("auto", True))
        self.assertTrue(R.usa_respaldo_directo("forzar", True))
        self.assertFalse(R.usa_respaldo_directo("off", False))


class FalsoRespaldo:
    def __init__(self):
        self.avisos, self.lotes = [], []

    def anotar_aviso(self, motivo):
        self.avisos.append(motivo)

    def evaluar_lote(self, pids):
        self.lotes.append(list(pids))
        return [{"pid": p, "escrito": True, "aprobado": False, "nota": 70, "resumen": "respaldo", "respaldo": True} for p in pids]


class FalsoAnthropic:
    def __init__(self, accion):
        self.accion, self.llamadas = accion, 0
        self.messages = types.SimpleNamespace(create=self._create)

    def _create(self, **kw):
        self.llamadas += 1
        r = self.accion
        if isinstance(r, Exception):
            raise r
        return r


def tool_use(**datos):
    return types.SimpleNamespace(content=[types.SimpleNamespace(type="tool_use", name="escribir_calidad", id="t1", input=datos)])


class TestEnganche(Base):
    def lote(self, accion, modo="auto", directo=False, n=3):
        pids = []
        for i in range(n):
            pid = f"81{i}_promo_prueba"
            self.pieza(pid)
            pids.append(pid)
        fr = FalsoRespaldo()
        cli = None if directo else FalsoAnthropic(accion)
        res = ca.evaluar_lote(cli, self.sistema, pids, modo, directo, respaldo=fr)
        return res, fr, cli, pids

    def test_cae_al_respaldo_por_cada_error_permanente(self):
        for e in (err(401), err(402), err(403), err(400, "Your credit balance is too low"), err(None, nombre="AuthenticationError")):
            res, fr, cli, pids = self.lote(e)
            self.assertEqual(len(fr.lotes), 1, repr(e))
            self.assertEqual(sorted(fr.lotes[0]), sorted(pids))
            self.assertEqual(len(fr.avisos), 1)
            self.assertTrue(all(r.get("respaldo") for r in res))

    def test_no_activa_por_429_5xx_timeouts(self):
        for e in (err(429), err(500), err(503), err(529, "overloaded"), err(None, "t", nombre="APITimeoutError"), err(None, "c", nombre="APIConnectionError")):
            res, fr, cli, pids = self.lote(e)
            self.assertEqual(fr.lotes, [], repr(e))
            self.assertEqual(fr.avisos, [])
            self.assertTrue(all(not r["escrito"] and not r.get("respaldo") for r in res))
            self.assertTrue(all(self.calidad(p) is None for p in pids))

    def test_off_no_usa_respaldo_ni_con_error_permanente(self):
        res, fr, cli, pids = self.lote(err(401), modo="off")
        self.assertEqual(fr.lotes, [])
        self.assertTrue(all(not r["escrito"] for r in res))

    def test_forzar_y_sin_clave_no_llaman_a_anthropic(self):
        res, fr, cli, pids = self.lote(None, modo="forzar", directo=True)
        self.assertEqual(len(fr.lotes[0]), 3)
        self.assertEqual(len(fr.avisos), 1)
        self.assertIn("forzar", fr.avisos[0])
        res, fr, cli, pids = self.lote(None, modo="auto", directo=True)
        self.assertIn("ANTHROPIC_API_KEY", fr.avisos[0])

    def test_con_anthropic_funcionando_todo_igual(self):
        ok = tool_use(aprobado=True, nota=92, comentario="Bien", motivos=[])
        res, fr, cli, pids = self.lote(ok)
        self.assertEqual(fr.lotes, [])
        self.assertEqual(fr.avisos, [])
        self.assertEqual(cli.llamadas, 3)
        for p in pids:
            c = self.calidad(p)
            self.assertEqual(c["revisor"], "Calidad (API)")
            self.assertTrue(c["aprobado"])
            self.assertNotIn("respaldo", c)
        self.assertFalse(os.path.exists(os.path.join(self.stash, "registro.txt")))

    def test_un_error_permanente_corta_las_llamadas_siguientes(self):
        with mock.patch.object(ca, "HILOS", 1):
            res, fr, cli, pids = self.lote(err(401), n=4)
        self.assertEqual(cli.llamadas, 1)           # las demás piezas ni se intentan con Anthropic
        self.assertEqual(len(fr.lotes[0]), 4)

    def test_aviso_dos_lineas_en_stash(self):
        R.anotar_aviso("AuthenticationError 401 con sk-ant-api03-SECRETOSECRETOSECRETO12345", stash=self.stash)
        reg = open(os.path.join(self.stash, "registro.txt"), encoding="utf-8").read()
        pen = open(os.path.join(self.stash, "pendiente.txt"), encoding="utf-8").read()
        self.assertIn("AVISO CALIDAD", reg)
        self.assertEqual(len(reg.strip().splitlines()), 1)
        self.assertIn("Calidad en respaldo Gemini (", pen)
        self.assertIn("revisar saldo/clave de Anthropic", pen)
        self.assertEqual(len(pen.strip().splitlines()), 1)

    def test_no_reevalua_visto_bueno_del_dueno(self):
        d = self.pieza("820_promo_dueno")
        json.dump({"aprobado": True, "nota": 95, "aprobado_por": "dueño", "fecha": "2026-12-11T11:00:00Z"}, open(os.path.join(d, "calidad.json"), "w"))
        pend, al_dia, _ = ca.piezas_pendientes()
        self.assertNotIn("820_promo_dueno", pend)
        self.assertIn("820_promo_dueno", al_dia)


class TestReglasMecanicas(Base):
    def evalua(self, d, claves=((1, "k1"),)):
        post_fn = Cuenta(respuesta_gemini())
        res = R.evaluar_pieza(cliente(post_fn, claves), self.sistema, os.path.basename(d), inspeccionar=lambda pid, post: VIDEO_OK)
        return res, post_fn

    def test_control_audio_falso_rechaza_sin_gemini(self):          # el fallo del 613
        bl = ["dura 65.6 s (máximo 30)", "voz distinta del guion: faltan ['pero', 'que', 'dices', 'loco', 'sin', 'datos'], sobran [] (rehacer esas frases)"]
        d = self.pieza(control={"aprobado": False, "bloqueos": bl})
        res, gem = self.evalua(d)
        self.assertEqual(gem.n, 0)
        c = self.calidad()
        self.assertFalse(c["aprobado"])
        self.assertLess(c["nota"], 90)
        self.assertEqual(c["revisor"], "Calidad (Gemini respaldo)")
        self.assertTrue(res["escrito"])
        self.assertIn("control_audio", c["motivos"][0])

    def test_control_audio_solo_con_falsos_bloqueos_no_rechaza(self):
        for bl in (["dura 59.3 s (máximo 30)"], ["voz distinta del guion: faltan ['eme', 'eme'], sobran ['m', 'm'] (rehacer esas frases)"],
                   ["silencio de 0.64 s entre 12.7 y 13.4 s (máximo 0.6 s)"]):
            self.assertEqual(R.reglas_texto("810_p", {"app": "x", "texto": "t\n" + CIERRE}, None, None, {"aprobado": False, "bloqueos": bl}), [], bl)

    def test_bloqueos_graves(self):
        for bl in (["silencio de 0.72 s entre 12.7 y 13.4 s (máximo 0.6 s)"], ["falta el giro (escena «remate»)"], ["muletillas «ehm» en la voz: ['ehm']"]):
            self.assertTrue(R.reglas_texto("810_p", {"app": "x", "texto": "t\n" + CIERRE}, None, None, {"aprobado": False, "bloqueos": bl}), bl)
        self.assertTrue(R.reglas_texto("810_p", {"app": "x", "texto": "t\n" + CIERRE}, None, None, {"aprobado": False, "bloqueos": []}))

    def test_textos_prohibidos_y_cierre(self):
        casos = {"moraleja": "Situación.\nMoraleja: hay que prevenir.\n" + CIERRE,
                 "embudo": "Situación.\nComenta QUIERO y te envío el enlace\n" + CIERRE,
                 "embudo2": "Situación. Comenta PRUEBA y te lo mando por privado\n" + CIERRE,
                 "cierre": "Situación sin cierre obligatorio."}
        for nombre, texto in casos.items():
            d = self.pieza(f"83_{nombre}_promo", texto=texto)
            res, gem = self.evalua(d)
            self.assertEqual(gem.n, 0, nombre)
            self.assertFalse(self.calidad(f"83_{nombre}_promo")["aprobado"], nombre)

    def test_texto_limpio_pasa_lo_mecanico(self):
        self.assertEqual(R.reglas_texto("810_p", {"app": "x", "texto": "Mándaselo a un amigo.\n" + CIERRE}, None, None, None), [])
        self.assertEqual(R.reglas_texto("811_p", {"app": "x", "texto": "App gratis: enlace en el perfil"}, None, None, None), [])

    def test_recorte_titulo_youtube_largo(self):
        post = {"tipo": "recorte", "texto": "x\n" + CIERRE, "youtube": {"titulo": "T" * 46 + " #Shorts"}}
        self.assertTrue(any("YouTube" in m for m in R.reglas_texto("rec1_jambo_x", post, None, None, None)))

    def test_reglas_video(self):
        promo = {"app": "x"}
        base = {"duracion_s": 30.0, "silencios": [], "audio": {"lufs_medido": -14.0, "pico_real_medido_db": -1.5}}
        self.assertEqual(R.reglas_video("810_p", promo, base), [])
        self.assertTrue(R.reglas_video("810_p", promo, {**base, "duracion_s": 60.0}))                                   # promo 25-45 s
        self.assertTrue(R.reglas_video("810_p", promo, {**base, "silencios": [{"inicio_s": 5, "fin_s": 7, "duracion_s": 2.0}]}))
        jambo = {}
        j = {**base, "duracion_s": 56.0}
        self.assertEqual(R.reglas_video("609_jambo_x", jambo, j), [])
        self.assertTrue(R.reglas_video("609_jambo_x", jambo, {**j, "silencios": [{"inicio_s": 12.7, "fin_s": 13.4, "duracion_s": 0.72}]}))
        self.assertEqual(R.reglas_video("609_jambo_x", jambo, {**j, "silencios": [{"inicio_s": 12.7, "fin_s": 13.34, "duracion_s": 0.64}]}), [])
        self.assertTrue(R.reglas_video("609_jambo_x", jambo, {**j, "audio": {"lufs_medido": -17.0, "pico_real_medido_db": -1.5}}))
        self.assertTrue(R.reglas_video("609_jambo_x", jambo, {**j, "audio": {"lufs_medido": -14.0, "pico_real_medido_db": -0.2}}))
        self.assertEqual(R.reglas_video("810_p", promo, {**base, "audio": {"lufs_medido": -15.5, "pico_real_medido_db": 0.0}}), [])   # promos: sin masterizar

    def test_rechazo_mecanico_por_video(self):
        d = self.pieza()
        post_fn = Cuenta(respuesta_gemini())
        mala = ({"duracion_s": 80.0, "silencios": [], "audio": {}}, [])
        res = R.evaluar_pieza(cliente(post_fn), self.sistema, "810_promo_prueba", inspeccionar=lambda pid, post: mala)
        self.assertEqual(post_fn.n, 0)
        self.assertFalse(self.calidad()["aprobado"])


class TestGemini(Base):
    def evalua(self, post_fn, inspeccionar=lambda pid, post: VIDEO_OK, claves=((1, "k1"), (2, "k2"), (3, "k3"))):
        self.pieza()
        cli = cliente(post_fn, claves)
        return R.evaluar_pieza(cli, self.sistema, "810_promo_prueba", inspeccionar=inspeccionar), cli

    def test_aprueba_solo_si_gemini_da_90_o_mas(self):
        res, _ = self.evalua(Cuenta(respuesta_gemini(aprobado=True, nota=93)))
        c = self.calidad()
        self.assertTrue(c["aprobado"])
        self.assertEqual(c["nota"], 93)
        self.assertEqual(c["revisor"], "Calidad (Gemini respaldo)")
        self.assertTrue(os.path.exists(os.path.join(self.stash, "piezas", "810_promo_prueba.json")))   # para que guardar() lo suba

    def test_nota_baja_o_incoherente_rechaza(self):
        self.evalua(Cuenta(respuesta_gemini(aprobado=True, nota=85, motivos=["flojo"])))
        self.assertFalse(self.calidad()["aprobado"])
        self.evalua(Cuenta(respuesta_gemini(aprobado=False, nota=95, motivos=["no gusta"])))
        self.assertFalse(self.calidad()["aprobado"])
        self.evalua(Cuenta(respuesta_gemini(aprobado=False, nota=60, motivos=[])))
        c = self.calidad()
        self.assertFalse(c["aprobado"])
        self.assertTrue(c["motivos"] and c["como_arreglarlo"])

    def test_todo_503_deja_la_pieza_sin_veredicto(self):
        d = self.pieza()
        previa = {"aprobado": False, "nota": 70, "fecha": "2026-12-10T00:00:00Z", "revisor": "Calidad (API)"}
        json.dump(previa, open(os.path.join(d, "calidad.json"), "w"))
        cli = cliente(Cuenta(http_error(503)))
        res = R.evaluar_pieza(cli, self.sistema, "810_promo_prueba", inspeccionar=lambda pid, post: VIDEO_OK)
        self.assertFalse(res["escrito"])
        self.assertIn("sin veredicto", res["resumen"])
        self.assertEqual(self.calidad(), previa)                  # nada escrito, jamás aprobada por defecto
        self.assertGreater(cli.peticiones, 1)                       # reintentó con espera y rotó de modelo

    def test_todo_429_sin_cuota(self):
        res, cli = self.evalua(Cuenta(http_error(429)))
        self.assertFalse(res["escrito"])
        self.assertIsNone(self.calidad())

    def test_429_rota_a_la_siguiente_clave(self):
        f = Cuenta(http_error(429), respuesta_gemini(aprobado=True, nota=92))
        res, cli = self.evalua(f)
        self.assertTrue(res["escrito"])
        self.assertEqual(f.claves[:2], ["k3", "k2"])                 # empieza por la última clave (la 1 es del Guionista)

    def test_rota_de_modelo_si_503(self):
        usados = []

        def post_fn(modelo, clave, body):
            usados.append(modelo)
            if modelo == R.MODELOS[0]:
                raise http_error(503)
            return respuesta_gemini(aprobado=True, nota=91)
        res, cli = self.evalua(post_fn)
        self.assertTrue(res["escrito"])
        self.assertIn(R.MODELOS[1], usados)
        self.assertNotIn("gemini-4-hydrogen", R.MODELOS)

    def test_sin_video_no_hay_veredicto(self):
        def sin_video(pid, post):
            raise RuntimeError("HTTP 404")
        f = Cuenta(respuesta_gemini())
        res, _ = self.evalua(f, inspeccionar=sin_video)
        self.assertFalse(res["escrito"])
        self.assertEqual(f.n, 0)
        self.assertIsNone(self.calidad())

    def test_respuesta_sin_json_valido_sin_veredicto(self):
        res, _ = self.evalua(Cuenta({"candidates": [{"content": {"parts": [{"text": "no soy json"}]}}]}))
        self.assertFalse(res["escrito"])
        self.assertIsNone(self.calidad())
        res, _ = self.evalua(Cuenta({"promptFeedback": {"blockReason": "SAFETY"}}))
        self.assertFalse(res["escrito"])

    def test_tope_de_peticiones(self):
        self.pieza()
        cli = R.ClienteGemini(presentes=[(1, "k1")], post_fn=Cuenta(http_error(503)), dormir=lambda s: None, max_peticiones=5)
        R.evaluar_pieza(cli, self.sistema, "810_promo_prueba", inspeccionar=lambda pid, post: VIDEO_OK)
        self.assertLessEqual(cli.peticiones, 5)

    def test_las_claves_nunca_salen_en_la_salida(self):
        res, _ = self.evalua(Cuenta(http_error(503)), claves=((1, "AIzaSyCLAVEQUENODEBEVERSE0123456789abc"),))
        self.assertNotIn("AIzaSy", json.dumps(res))

    def test_lote_respeta_max_piezas_en_main_directo(self):
        """main() sin ANTHROPIC_API_KEY (modo auto): va directo al respaldo y evalúa como mucho CALIDAD_MAX_PIEZAS piezas."""
        for i in range(3):
            self.pieza(f"84{i}_promo_prueba")
        f = Cuenta(respuesta_gemini(aprobado=True, nota=92))
        env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(ca, "MAX_PIEZAS", 2), \
                mock.patch.object(ca, "inspeccionar_video", lambda pid, post: VIDEO_OK), mock.patch.object(sys, "argv", ["calidad_api.py"]), \
                mock.patch.object(R, "claves_respaldo", lambda p=None: [(1, "k1")]), mock.patch.object(R, "_post_http", f), mock.patch.object(ca, "_sistema", lambda: "S"):
            ca.main()
        hechas = [p for p in os.listdir(self.cola) if self.calidad(p)]
        self.assertEqual(len(hechas), 2)
        self.assertEqual(f.n, 2)
        self.assertIn("AVISO CALIDAD", open(os.path.join(self.stash, "registro.txt"), encoding="utf-8").read())
        self.assertIn("[respaldo Gemini]", open(ca.TABLON, encoding="utf-8").read())


class TestGuardar(unittest.TestCase):
    """`calidad_api.guardar()` sube también el AVISO de registro.log y UNA línea al día de pendiente_usuario.md. Con un repo git temporal y un origin local."""
    def setUp(self):
        import subprocess
        self.sp = subprocess
        self.tmp = tempfile.mkdtemp(prefix="test_guardar_")
        self.origin = os.path.join(self.tmp, "origin.git")
        self.repo = os.path.join(self.tmp, "repo")
        env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
        self.env = env
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", self.origin], check=True)
        os.makedirs(os.path.join(self.repo, "cola", "810_promo_prueba"))
        os.makedirs(os.path.join(self.repo, "equipo"))
        json.dump({"video_externo": "http://x/v.mp4"}, open(os.path.join(self.repo, "cola", "810_promo_prueba", "post.json"), "w"))
        open(os.path.join(self.repo, "equipo", "tablon.md"), "w").write("tablon\n")
        open(os.path.join(self.repo, "equipo", "pendiente_usuario.md"), "w").write("# Pendiente del dueño\n")
        open(os.path.join(self.repo, "registro.log"), "w").write("inicio\n")
        for c in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "base"], ["remote", "add", "origin", self.origin], ["push", "-q", "origin", "main"]):
            subprocess.run(["git", *c], cwd=self.repo, check=True, env=env)
        self.stash = os.path.join(self.tmp, "stash")
        self._p = [mock.patch.object(ca, "RAIZ", self.repo), mock.patch.object(ca, "COLA", os.path.join(self.repo, "cola")),
                   mock.patch.object(ca, "TABLON", os.path.join(self.repo, "equipo", "tablon.md")), mock.patch.object(ca, "STASH", self.stash),
                   mock.patch.dict(os.environ, env)]
        for p in self._p:
            p.start()

    def tearDown(self):
        for p in self._p:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def sube(self):
        os.makedirs(os.path.join(self.stash, "piezas"), exist_ok=True)
        json.dump({"calidad": {"aprobado": False, "nota": 75, "revisor": R.REVISOR}, "video_externo": "http://x/v.mp4"},
                  open(os.path.join(self.stash, "piezas", "810_promo_prueba.json"), "w"))
        R.anotar_aviso("AuthenticationError 401", stash=self.stash)
        self.assertEqual(ca.guardar(), 0)
        clon = os.path.join(self.tmp, "clon")
        self.sp.run(["git", "clone", "-q", self.origin, clon], check=True, env=self.env)
        return clon

    def test_sube_aviso_y_una_linea_al_dia(self):
        clon = self.sube()
        self.assertIn("AVISO CALIDAD", open(os.path.join(clon, "registro.log"), encoding="utf-8").read())
        pen = open(os.path.join(clon, "equipo", "pendiente_usuario.md"), encoding="utf-8").read()
        self.assertEqual(pen.count("Calidad en respaldo Gemini"), 1)
        self.assertEqual(json.load(open(os.path.join(clon, "cola", "810_promo_prueba", "calidad.json")))["revisor"], R.REVISOR)
        shutil.rmtree(clon)
        clon = self.sube()                                       # segunda pasada el mismo día: otro AVISO en registro.log, pero la línea de pendiente_usuario.md no se repite
        pen = open(os.path.join(clon, "equipo", "pendiente_usuario.md"), encoding="utf-8").read()
        self.assertEqual(pen.count("Calidad en respaldo Gemini"), 1)
        self.assertEqual(open(os.path.join(clon, "registro.log"), encoding="utf-8").read().count("AVISO CALIDAD"), 2)

    def test_sin_respaldo_guardar_sigue_igual(self):
        os.makedirs(os.path.join(self.stash, "piezas"), exist_ok=True)
        json.dump({"calidad": {"aprobado": True, "nota": 92, "revisor": "Calidad (API)"}, "video_externo": "http://x/v.mp4"},
                  open(os.path.join(self.stash, "piezas", "810_promo_prueba.json"), "w"))
        self.assertEqual(ca.guardar(), 0)
        clon = os.path.join(self.tmp, "clon")
        self.sp.run(["git", "clone", "-q", self.origin, clon], check=True, env=self.env)
        self.assertNotIn("AVISO", open(os.path.join(clon, "registro.log"), encoding="utf-8").read())
        self.assertNotIn("respaldo", open(os.path.join(clon, "equipo", "pendiente_usuario.md"), encoding="utf-8").read())


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Pruebas del bloque V8 «Risa y enganche» (04/12/2026, orden del dueño: «no me parecen graciosos ni con enganche»): corte de fecha, política
de Calidad sobre el veredicto del modelo, contexto y esquema de calidad_api.py, prueba de la risa de autocritica_gemini.py y lo que declara
equipo/estandar_calidad.md. Sin red, sin API, sin créditos."""
import glob
import json
import os
import shutil
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autocritica_gemini as ac   # noqa: E402
import calidad_api as ca          # noqa: E402
import version_guion as vg        # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EJEMPLOS = sorted(glob.glob(os.path.join(RAIZ, "equipo", "guiones_gemini", "ejemplos_v7", "*.json")))
RISAS = [{"frase": "Yo a su edad ya vivía con mi madre.", "mecanismo": "lógica absurda defendida en serio"},
         {"frase": "Ha vendido una: a su madre.", "mecanismo": "literalidad y cifra exacta"}]
GANCHO_SI = {"cumple": True, "por_que": "acusación con cifra que solo se resuelve en el remate"}
GANCHO_NO = {"cumple": False, "por_que": "anuncia lo que pasa, no abre pregunta"}


def guion(generado):
    return {"_generado": generado, "titulo_capitulo": "x", "escenas": []}


V8 = guion("2026-12-04T14:00:00Z")
PREVIO = guion("2026-12-04T08:59:42Z")     # v7, anterior al corte v8
ANTIGUO = {"_generado": "2026-11-29T10:00:00Z", "escenas": []}


def cargar(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


# El episodio que Calidad aprobó con un 94 sin un solo chiste (orden del dueño 04/12/2026), como guion v8.
SIN_CHISTE = {
    "generado": "2026-12-04T15:00:00Z", "titulo_capitulo": "El décimo", "moraleja": "Firmar las participaciones evita perder los premios compartidos.",
    "coletillas": {"rosa": "Yo mando, tú lo piensas", "felipe": "Eso lo vi yo en un vídeo", "sindy": "Te lo digo a la cara", "jambo": "Dame algo, por mis hijos",
                   "neo": "Procedo con calma"},
    "escenas": [
        {"e": "gancho", "h": "felipe", "t": "¡Rosa, ha tocado el décimo de lotería!"},
        {"e": "gag", "h": "rosa", "t": "¡Manda huevos! Yo mando, tú lo piensas. ¡Enséñame el papel!"},
        {"e": "gag", "h": "jambo", "t": "Illo, dame algo, por mis hijos."},
        {"e": "gag", "h": "sindy", "t": "¡Que lo resuelva el Neo!"},
        {"e": "remate", "h": "neo", "t": "Procedo con calma. La captura bancaria demuestra que el Pintas no pagó el décimo."},
    ],
}


class Corte(unittest.TestCase):
    def test_corte_y_fecha(self):
        self.assertEqual(ca.V8_CORTE, "2026-12-04T14:00:00Z")
        self.assertEqual(ac.V8_CORTE, ca.V8_CORTE)
        self.assertTrue(ca.es_v8(V8))
        self.assertTrue(ca.es_v8({"generado": "2026-12-04T15:00:00+01:00"}))     # 14:00 UTC escrito con hora de Madrid
        self.assertFalse(ca.es_v8({"generado": "2026-12-04T14:59:00+01:00"}))
        self.assertFalse(ca.es_v8(PREVIO))
        self.assertFalse(ca.es_v8(ANTIGUO))

    def test_fecha_desconocida_no_bloquea(self):
        for g in ({}, {"_generado": "ayer"}, None, []):
            self.assertFalse(ca.es_v8(g))

    def test_un_guion_v8_siempre_es_v7(self):
        self.assertTrue(vg.es_v7(V8))


class Normalizar(unittest.TestCase):
    def test_risas(self):
        self.assertEqual(ca.lista_risas(RISAS), RISAS)
        self.assertEqual(ca.lista_risas(json.dumps(RISAS)), RISAS)
        self.assertEqual(ca.lista_risas([{"frase": "¡Manda huevos!", "mecanismo": ""}, "suelta", {"mecanismo": "regla de tres"}, None]), [])
        self.assertEqual(ca.lista_risas(None), [])
        self.assertEqual(ca.lista_risas("ninguna"), [])

    def test_gancho(self):
        self.assertEqual(ca.gancho_cero(GANCHO_SI), GANCHO_SI)
        self.assertTrue(ca.gancho_cero("Sí: acusación con cifra")["cumple"])
        self.assertFalse(ca.gancho_cero("No, es una queja suelta")["cumple"])
        self.assertFalse(ca.gancho_cero(None)["cumple"])
        self.assertFalse(ca.gancho_cero({"cumple": "false", "por_que": "x"})["cumple"])
        self.assertTrue(ca.gancho_cero(True)["cumple"])


class PoliticaRisa(unittest.TestCase):
    def test_v8_aprobado_sin_risas_nunca_pasa(self):
        d = {"aprobado": True, "nota": 94, "comentario": "cumple todo", "risas_detectadas": [], "gancho_segundo_cero": GANCHO_SI}
        accion, out, _ = ca.politica_risa(d, V8, 0)
        self.assertEqual(accion, "forzar")
        self.assertFalse(out["aprobado"]); self.assertEqual(out["nota"], 89)
        self.assertTrue(any(m.startswith("V8 RISA") for m in out["motivos"]))
        self.assertIn("manual_humor", out["como_arreglarlo"])
        self.assertTrue(d["aprobado"])   # no muta la entrada

    def test_v8_con_una_sola_risa_o_sin_gancho_no_pasa(self):
        una = {"aprobado": True, "nota": 92, "risas_detectadas": RISAS[:1], "gancho_segundo_cero": GANCHO_SI}
        self.assertEqual(ca.politica_risa(una, V8, 0)[0], "forzar")
        sin_gancho = {"aprobado": True, "nota": 95, "risas_detectadas": RISAS, "gancho_segundo_cero": GANCHO_NO}
        accion, out, _ = ca.politica_risa(sin_gancho, V8, 0)
        self.assertEqual(accion, "forzar"); self.assertLessEqual(out["nota"], 89)
        self.assertTrue(any(m.startswith("V8 GANCHO") for m in out["motivos"]))

    def test_v8_con_dos_risas_y_gancho_pasa_tal_cual(self):
        d = {"aprobado": True, "nota": 93, "comentario": "hace gracia", "risas_detectadas": RISAS, "gancho_segundo_cero": GANCHO_SI}
        accion, out, _ = ca.politica_risa(d, V8, 0)
        self.assertEqual(accion, "ok")
        self.assertTrue(out["aprobado"]); self.assertEqual(out["nota"], 93)
        self.assertEqual(out["risas_detectadas"], RISAS); self.assertEqual(out["gancho_segundo_cero"], GANCHO_SI)

    def test_v8_sin_campos_se_pide_una_vez_y_luego_se_fuerza(self):
        d = {"aprobado": True, "nota": 94}
        accion, _, aviso = ca.politica_risa(d, V8, 0)
        self.assertEqual(accion, "reintentar"); self.assertIn("risas_detectadas", aviso)
        accion, out, _ = ca.politica_risa(d, V8, ca.REINTENTOS_RISA)
        self.assertEqual(accion, "forzar"); self.assertFalse(out["aprobado"])

    def test_v8_ya_rechazado_no_se_toca_la_nota(self):
        d = {"aprobado": False, "nota": 70, "motivos": ["pico de audio"], "risas_detectadas": [], "gancho_segundo_cero": GANCHO_NO}
        accion, out, _ = ca.politica_risa(d, V8, 0)
        self.assertEqual(accion, "ok"); self.assertEqual(out["nota"], 70); self.assertEqual(out["motivos"], ["pico de audio"])

    def test_anterior_al_corte_aprobado_sin_risas_no_se_bloquea(self):
        for g in (PREVIO, ANTIGUO):
            for d in ({"aprobado": True, "nota": 91, "risas_detectadas": [], "gancho_segundo_cero": GANCHO_NO}, {"aprobado": True, "nota": 91}):
                accion, out, _ = ca.politica_risa(d, g, 0)
                self.assertEqual(accion, "ok")
                self.assertTrue(out["aprobado"]); self.assertEqual(out["nota"], 91)
                self.assertEqual(out["risas_detectadas"], []); self.assertFalse(out["gancho_segundo_cero"]["cumple"])

    def test_anterior_al_corte_rechazado_solo_por_v8_se_reintenta_y_no_se_escribe(self):
        d = {"aprobado": False, "nota": 85, "motivos": ["V8 RISA: no hay dos risas claras", "Falla la prueba de la risa: gancho sin pregunta"]}
        accion, _, aviso = ca.politica_risa(d, PREVIO, 0)
        self.assertEqual(accion, "reintentar"); self.assertIn("SOLO BAJA NOTA", aviso)
        self.assertEqual(ca.politica_risa(d, PREVIO, ca.REINTENTOS_RISA)[0], "omitir")

    def test_anterior_al_corte_rechazado_por_otros_motivos_se_escribe(self):
        d = {"aprobado": False, "nota": 80, "motivos": ["V8 RISA: una sola risa", "pico de audio por encima de -1 dBFS"]}
        accion, out, _ = ca.politica_risa(d, PREVIO, 0)
        self.assertEqual(accion, "ok"); self.assertFalse(out["aprobado"]); self.assertEqual(len(out["motivos"]), 2)

    def test_patron_no_confunde_la_seccion_v8_de_retencion(self):
        self.assertFalse(ca.PATRON_MOTIVO_V8.search("B1 del estándar v8 (retención): gancho descriptivo"))
        self.assertFalse(ca.PATRON_MOTIVO_V8.search("versión V8.1 del primer fotograma"))
        self.assertTrue(ca.PATRON_MOTIVO_V8.search("Bloque V8: sin risas"))


class ContextoCalidad(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.viejo = ca.COLA
        ca.COLA = self.d
        self.addCleanup(setattr, ca, "COLA", self.viejo)

    def pieza(self, pid, g, post=None):
        os.makedirs(os.path.join(self.d, pid), exist_ok=True)
        for nombre, datos in (("guion.json", g), ("post.json", post or {"tipo": "reel"})):
            with open(os.path.join(self.d, pid, nombre), "w", encoding="utf-8") as f:
                json.dump(datos, f, ensure_ascii=False)
        return post or {"tipo": "reel"}

    def test_linea_v8_por_pieza(self):
        post = self.pieza("570_jambo_a", V8)
        t = ca._bloque_version("570_jambo_a", post, V8, None)
        self.assertIn("V8 ES BLOQUEANTE", t); self.assertIn("nota máxima es 89", t); self.assertIn(ca.V8_CORTE, t)
        self.assertIn("BLOQUEANTES", t)     # sigue el bloque v7 (lo comprueba guardia_calidad.py)
        t = ca._bloque_version("570_jambo_a", post, PREVIO, None)
        self.assertIn("V8 SOLO BAJA NOTA, NO BLOQUEA", t); self.assertNotIn("V8 ES BLOQUEANTE", t); self.assertIn("BLOQUEANTES", t)
        t = ca._bloque_version("570_jambo_a", post, ANTIGUO, None)
        self.assertIn("ANTIGUO", t); self.assertIn("NO SE APLICAN", t); self.assertIn("V8 SOLO BAJA NOTA", t)
        self.assertEqual(ca._bloque_version("101_app", post, V8, None), "")
        self.assertEqual(ca._bloque_version("rec570_gancho", {"tipo": "recorte"}, V8, None), "")
        self.assertIn("V8 ES BLOQUEANTE", ca._bloque_contexto("570_jambo_a", post, None, V8, None))

    def test_sistema_lleva_el_bloque_y_el_manual(self):
        s = ca._sistema()
        for trozo in ("RISA Y ENGANCHE (bloque V8", "risas_detectadas", "gancho_segundo_cero", "Prueba de la risa", "## V8 (04/12/2026): RISA Y ENGANCHE",
                      "Lecciones fijas del manual de humor v8", "política de partidos", "falta la coletilla de X", "nombre y apellido"):
            self.assertIn(trozo, s)

    def test_esquema_compatible(self):
        esquema = next(h for h in ca.HERRAMIENTAS if h["name"] == "escribir_calidad")["input_schema"]
        self.assertEqual(esquema["required"], ["aprobado", "nota"])     # quien lee calidad.json no depende de los campos nuevos
        for k in ("aprobado", "nota", "motivos", "como_arreglarlo", "comentario", "risas_detectadas", "gancho_segundo_cero"):
            self.assertIn(k, esquema["properties"])
        self.assertEqual(esquema["properties"]["risas_detectadas"]["items"]["required"], ["frase", "mecanismo"])

    def _cliente(self, entradas):
        """Cliente falso de Anthropic: en cada turno llama a escribir_calidad con la siguiente entrada."""
        cola = list(entradas)
        vistos = []

        def create(**kw):
            vistos.append(kw)
            return types.SimpleNamespace(content=[types.SimpleNamespace(type="tool_use", name="escribir_calidad", id="t%d" % len(vistos), input=cola.pop(0))])
        return types.SimpleNamespace(messages=types.SimpleNamespace(create=create)), vistos

    def test_evaluar_pieza_v8_sin_chiste_queda_rechazada_con_los_campos(self):
        self.pieza("570_jambo_a", V8)
        cliente, vistos = self._cliente([{"aprobado": True, "nota": 94, "comentario": "cumple todas las casillas"},
                                         {"aprobado": True, "nota": 94, "comentario": "cumple", "risas_detectadas": [], "gancho_segundo_cero": GANCHO_NO}])
        with mock.patch.object(ca, "STASH", os.path.join(self.d, "_stash")), mock.patch.object(vg, "comprobaciones_pieza", lambda *a, **k: []):
            r = ca.evaluar_pieza(cliente, "sistema", "570_jambo_a")
        self.assertEqual(len(vistos), 2)     # la primera vez se le piden los campos
        self.assertTrue(r["escrito"]); self.assertFalse(r["aprobado"]); self.assertEqual(r["nota"], 89)
        cal = cargar(os.path.join(self.d, "570_jambo_a", "calidad.json"))
        self.assertFalse(cal["aprobado"]); self.assertEqual(cal["risas_detectadas"], []); self.assertFalse(cal["gancho_segundo_cero"]["cumple"])
        self.assertTrue(all(isinstance(m, str) for m in cal["motivos"])); self.assertIn("fecha", cal); self.assertEqual(cal["revisor"], "Calidad (API)")

    def test_evaluar_pieza_v8_con_risa_se_aprueba_y_guarda_los_campos(self):
        self.pieza("571_jambo_b", V8)
        cliente, _ = self._cliente([{"aprobado": True, "nota": 93, "comentario": "hace gracia", "risas_detectadas": RISAS, "gancho_segundo_cero": GANCHO_SI}])
        with mock.patch.object(ca, "STASH", os.path.join(self.d, "_stash")), mock.patch.object(vg, "comprobaciones_pieza", lambda *a, **k: []):
            r = ca.evaluar_pieza(cliente, "sistema", "571_jambo_b")
        self.assertTrue(r["aprobado"]); self.assertEqual(r["nota"], 93)
        cal = cargar(os.path.join(self.d, "571_jambo_b", "calidad.json"))
        self.assertEqual(cal["risas_detectadas"], RISAS); self.assertTrue(cal["gancho_segundo_cero"]["cumple"])

    def test_evaluar_pieza_anterior_al_corte_aprobada_no_se_bloquea(self):
        self.pieza("560_jambo_c", PREVIO)
        cliente, vistos = self._cliente([{"aprobado": True, "nota": 90, "comentario": "floja de risa, resta 4"}])
        with mock.patch.object(ca, "STASH", os.path.join(self.d, "_stash")), mock.patch.object(vg, "comprobaciones_pieza", lambda *a, **k: []):
            r = ca.evaluar_pieza(cliente, "sistema", "560_jambo_c")
        self.assertEqual(len(vistos), 1); self.assertTrue(r["aprobado"])
        self.assertEqual(cargar(os.path.join(self.d, "560_jambo_c", "calidad.json"))["risas_detectadas"], [])

    def test_promo_de_app_no_cambia(self):
        self.pieza("101_app", {"escenas": []})
        cliente, _ = self._cliente([{"aprobado": True, "nota": 92, "comentario": "ok"}])
        with mock.patch.object(ca, "STASH", os.path.join(self.d, "_stash")):
            r = ca.evaluar_pieza(cliente, "sistema", "101_app")
        self.assertTrue(r["aprobado"])
        self.assertNotIn("risas_detectadas", cargar(os.path.join(self.d, "101_app", "calidad.json")))


class Autocritica(unittest.TestCase):
    def test_prompt_lleva_manual_y_criterio_risa(self):
        p = ac._prompt_autocritica(SIN_CHISTE)
        for trozo in ("MANUAL DE HUMOR v8", "Prueba de la risa", "CRITERIO RISA", "'RISA:'", "golpes_con_mecanismo", "gancho_pregunta_abierta",
                      "## V8 (04/12/2026): RISA Y ENGANCHE", "FORMATO VIGENTE DE EL JAMBO", "politica de partidos", "NO BLOQUEANTE"):
            self.assertIn(trozo, p)
        self.assertNotIn("coletillas suenen a cada personaje", p)
        self.assertNotIn("'MEMORIA:', 'ESTANCIAS:'", p)     # el recuerdo ya no es motivo de rechazo

    def test_ejemplos_v8_del_repo_pasan_la_mecanica(self):
        self.assertGreaterEqual(len(EJEMPLOS), 3)
        for ruta in EJEMPLOS:
            ep = cargar(ruta)
            self.assertEqual(ac._comprobaciones_risa(ep), [], os.path.basename(ruta))
            self.assertEqual(ac._comprobaciones_risa({**ep, "generado": "2026-12-05T10:00:00Z"}), [], os.path.basename(ruta))
            self.assertEqual(ac._comprobaciones_mecanicas(ep), [], os.path.basename(ruta))

    def test_mecanica_caza_el_episodio_sin_chiste(self):
        m = ac._comprobaciones_risa(SIN_CHISTE)
        self.assertEqual(sum("solo una coletilla" in x for x in m), 2)       # el Pintas y «Que lo resuelva el Neo»
        self.assertTrue(any("folleto" in x for x in m))
        self.assertTrue(any("más de tres coletillas" in x for x in m))
        self.assertTrue(all(x.startswith("RISA:") for x in m))

    def test_mecanica_no_se_aplica_antes_del_corte(self):
        self.assertEqual(ac._comprobaciones_risa({**SIN_CHISTE, "generado": "2026-12-04T08:59:42Z"}), [])

    def test_coletilla_pegada_a_un_golpe_y_refranes_valen(self):
        ep = {"generado": "2026-12-04T15:00:00Z", "moraleja": "Quien te mete miedo, algo te quiere vender.",
              "coletillas": {"jambo": "Dame algo, por mis hijos", "rosa": "", "felipe": None},
              "escenas": [{"e": "gag", "t": "Vendo balizas, colega. Cuarenta tengo. Dame algo, por mis hijos."},
                          {"e": "gag", "t": "¡Asusta a su familia para venderle linternas! ¡Que lo resuelva el Neo!"}]}
        self.assertEqual(ac._comprobaciones_risa(ep), [])
        for refran in ("El enemigo no cena contigo; tu cuñado, sí.", "Si hay cola para un balcón, falla algo.", "Quien te enfada cada día vive de eso."):
            self.assertIsNone(ac._FOLLETO.search(refran))
        for folleto in ("Consultar la norma oficial evita bulos y sustos caros.", "Guardar los tickets asegura la devolución."):
            self.assertIsNotNone(ac._FOLLETO.search(folleto))

    def _procesar(self, ep, respuesta):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        ruta = os.path.join(d, "pendientes", "x.json"); os.makedirs(os.path.dirname(ruta))
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(ep, f, ensure_ascii=False)
        with mock.patch.object(ac, "REVISAR", os.path.join(d, "revisar")), mock.patch.object(ac, "_llamar_gemini", lambda p, k: json.dumps(respuesta)):
            r = ac.procesar_uno(ruta, "clave")
        destino = os.path.join(d, "revisar", "x.json") if r[1] else ruta
        return r, cargar(destino)["_autocritica_calidad"]

    def test_el_codigo_cuenta_los_golpes_aunque_el_modelo_diga_que_esta_bien(self):
        ep = cargar(EJEMPLOS[0])
        golpes = [{"frase": "a", "mecanismo": "regla de tres"}] * 3
        r, marca = self._procesar(ep, {"riesgo_rechazo": False, "motivos": [], "arreglo_sugerido": "", "golpes_con_mecanismo": golpes, "gancho_pregunta_abierta": True})
        self.assertTrue(r[1]); self.assertTrue(any(m.startswith("RISA: solo 3 golpe") for m in marca["motivos"]))
        r, marca = self._procesar(ep, {"riesgo_rechazo": False, "motivos": [], "golpes_con_mecanismo": golpes + golpes, "gancho_pregunta_abierta": False})
        self.assertTrue(r[1]); self.assertTrue(any("pregunta abierta" in m for m in marca["motivos"]))

    def test_guion_con_cuatro_golpes_y_gancho_pasa(self):
        ep = cargar(EJEMPLOS[0])
        golpes = [{"frase": "f%d" % i, "mecanismo": "comparación imposible"} for i in range(4)]
        r, marca = self._procesar(ep, {"riesgo_rechazo": False, "motivos": [], "arreglo_sugerido": "", "golpes_con_mecanismo": golpes, "gancho_pregunta_abierta": True})
        self.assertFalse(r[1]); self.assertEqual(marca["motivos"], []); self.assertEqual(len(marca["risa"]["golpes_con_mecanismo"]), 4)
        self.assertEqual(marca["fuente"], "gemini")

    def test_respuesta_con_el_formato_antiguo_sigue_valiendo(self):
        r, marca = self._procesar(cargar(EJEMPLOS[0]), {"riesgo_rechazo": False, "motivos": [], "arreglo_sugerido": ""})
        self.assertFalse(r[1]); self.assertNotIn("risa", marca)


class Estandar(unittest.TestCase):
    def setUp(self):
        with open(ca.ESTANDAR, encoding="utf-8") as f:
            self.t = f.read()

    def test_bloque_v8_con_peso_y_ambito(self):
        i = self.t.index("## V8 (04/12/2026): RISA Y ENGANCHE")
        self.assertLess(i, 6000)     # va arriba: Autocrítica lee los primeros 9000 caracteres del estándar
        bloque = self.t[i:self.t.index("## v11 (22/11/2026)")]
        for trozo in ("nota máxima 89", "risa (R2, R3) 30", "gancho en el segundo cero (R1) 20", "2026-12-04T14:00Z", "solo baja nota",
                      "risas_detectadas", "gancho_segundo_cero", "falta la coletilla de X", "nombre y apellido"):
            self.assertIn(trozo, bloque)
        self.assertEqual(ca.V8_CORTE[:16], "2026-12-04T14:00")

    def test_v6_solo_veta_politica_de_partidos(self):
        linea = next(l for l in self.t.split("\n") if l.startswith("V6. "))
        self.assertIn("política de partidos", linea); self.assertIn("sátira social", linea); self.assertIn("04/12/2026", linea)
        self.assertNotIn("sustancias nombradas; política.", self.t)

    def test_la_guardia_sigue_conforme(self):
        import guardia_calidad as G
        self.assertEqual(G.comprobar_estandar(), [])


class RecorteExpres(unittest.TestCase):
    """04/12/2026 (PR 77): el recorte es la versión exprés (gancho → golpe del giro → remate), con varios tramos unidos."""

    def test_bloque_de_recorte_acepta_la_version_expres(self):
        b = ca.BLOQUE_RECORTE
        for trozo in ("VERSIÓN EXPRÉS", "VARIOS TRAMOS", "LO ESPERADO", "ACABA EN EL REMATE", "SE VALE SOLA", "15-25 s", "40 ms", "`segmentos`", "listón de 90"):
            self.assertIn(trozo, b)
        self.assertRegex(b, r"«Episodio completo en el perfil» es OPCIONAL")
        self.assertNotIn("la llamada «Episodio completo en el perfil»", b)     # ya no se exige en la tarjeta
        self.assertNotIn("dice «Episodio completo en el perfil»", b)           # ni en el texto del post
        self.assertNotIn("Es un tramo de 15-25 s", b)

    def test_contexto_de_un_recorte_lleva_el_bloque_y_no_el_de_episodio(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        viejo = ca.COLA; ca.COLA = d; self.addCleanup(setattr, ca, "COLA", viejo)
        pid = "rec541_expres7_termostato_invierno"
        os.makedirs(os.path.join(d, pid))
        with open(os.path.join(d, pid, "recorte.json"), "w", encoding="utf-8") as f:
            json.dump({"tramo": "expres", "segmentos": [[0.0, 3.1], [20.4, 26.0], [41.2, 49.9]]}, f)
        t = ca._bloque_contexto(pid, {"tipo": "recorte"}, None, None, None)
        self.assertIn("VERSIÓN EXPRÉS", t); self.assertIn("20.4", t)
        self.assertNotIn("RISA Y ENGANCHE (bloque V8", t); self.assertNotIn("VERSIÓN DEL GUION", t)

    def test_estandar_describe_el_recorte_expres(self):
        with open(ca.ESTANDAR, encoding="utf-8") as f:
            t = f.read()
        i = t.index("## Recortes de El Jambo: versión exprés")
        bloque = t[i:t.index("## Reglas de formato")]
        for trozo in ("varios tramos", "gancho", "golpe del giro", "remate de Neo", "lo esperado", "es opcional", "acabe en el remate"):
            self.assertIn(trozo, bloque)


if __name__ == "__main__":
    unittest.main()

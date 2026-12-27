#!/usr/bin/env python3
"""Pruebas del formato nuevo del 10/12/2026 (herramientas/formato_serie.py): final «Sin créditos de uso.», padre de Rosa, cabra automática y
«¿Sabías que?». Sin red ni API: el cliente de Gemini es un falso y los datos van a carpetas temporales."""
import copy, glob, json, os, re, shutil, sys, tempfile, unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import formato_serie as FS
import guionista_gemini as gg
import montar_episodio as M

EJEMPLOS = sorted(glob.glob(os.path.join(RAIZ, "equipo", "guiones_gemini", "ejemplos_v7", "*.json")))


def ejemplo(i=0):
    with open(EJEMPLOS[i], encoding="utf-8") as f:
        return json.load(f)


def aislar(test):
    """Lo que el repo ya ha usado de verdad (capítulos, preguntas, coletillas) cambia cada día y no debe romper estas pruebas."""
    for p in (mock.patch.object(gg, "_capitulos_usados", return_value=set()),
              mock.patch.object(gg, "_preguntas_usadas", return_value=set()),
              mock.patch.object(gg, "_coletillas_recientes_por_personaje", return_value={}),
              mock.patch.object(gg, "_titulos_usados", return_value=set())):
        p.start()
        test.addCleanup(p.stop)


# --------------------------------------------------------------------------------------------- 1. final nuevo
class FinalNuevo(unittest.TestCase):
    def setUp(self):
        aislar(self)

    def test_final_nuevo_acepta_jambo_y_neo(self):
        ep = ejemplo()
        self.assertEqual(ep["pregunta_final"]["respuesta_neo"], "Sin créditos de uso.")
        self.assertEqual(gg._validar(copy.deepcopy(ep)), [])

    def test_final_antiguo_de_sindy_se_rechaza_en_episodios_nuevos(self):
        ep = ejemplo()
        pf = ep.pop("pregunta_final")
        ep["pregunta_existencial"] = {"id": "q052", "tema": "navidad", "texto": "Si Nochebuena es la noche buena, ¿cómo se llama la noche regular?", "respuesta_neo": "Sin datos suficientes."}
        errs = " ".join(gg._validar(copy.deepcopy(ep)))
        self.assertIn("final antiguo", errs)
        # el rescate de piezas ya montadas con el final antiguo sí lo admite
        self.assertEqual(gg._validar(copy.deepcopy(ep), final_antiguo_ok=True), [])
        self.assertEqual(pf["respuesta_neo"], "Sin créditos de uso.")

    def test_respuesta_de_neo_distinta_se_rechaza(self):
        ep = ejemplo(); ep["pregunta_final"]["respuesta_neo"] = "Sin datos suficientes."
        self.assertIn("Sin créditos de uso", " ".join(gg._validar(ep)))

    def test_pregunta_larga_o_vetada_se_rechaza(self):
        self.assertTrue(FS.validar_final({"texto": "¿" + " ".join(["si"] * 20) + "?", "respuesta_neo": FS.FRASE_NEO_FINAL}))
        self.assertTrue(FS.validar_final({"texto": "Si me muero, ¿me cobran el entierro?", "respuesta_neo": FS.FRASE_NEO_FINAL}))
        self.assertEqual(FS.validar_final({"texto": "Si el vídeo me grita, ¿le contesto yo?", "respuesta_neo": FS.FRASE_NEO_FINAL}), [])

    def test_formato_del_piloto_jambo_neo(self):
        pf = FS.final_de({"pregunta_final": {"jambo": "Si me trago un código de barras, ¿me cobran al salir?", "neo": "Sin créditos de uso."}})
        self.assertEqual(pf["respuesta_neo"], FS.FRASE_NEO_FINAL)
        esc = FS.escenas_final(pf)
        self.assertEqual([(e["h"], e["e"]) for e in esc], [("jambo", "pregunta"), ("neo", "pregunta")])
        self.assertEqual(esc[1]["t"], "Sin créditos de uso.")

    def test_migrar_final_antiguo(self):
        g = {"pregunta_existencial": {"id": "q1", "tema": "x", "texto": "Si me río de un chiste malo, ¿se lo debo al chiste?", "respuesta_neo": "Sin datos suficientes."}}
        g2, motivo = FS.migrar_final(g)
        self.assertIsNone(motivo)
        self.assertNotIn("pregunta_existencial", g2)
        self.assertEqual(g2["pregunta_final"]["respuesta_neo"], FS.FRASE_NEO_FINAL)
        g3, motivo = FS.migrar_final({"pregunta_existencial": {"texto": "¿" + " ".join(["si"] * 30) + "?"}})
        self.assertIn("regenerar", motivo)

    def test_montaje_pone_las_escenas_del_final_nuevo(self):
        g = ejemplo()
        escenas, _ = M.preparar(g)
        out = M.construir_guion(g, escenas)
        self.assertEqual([e["h"] for e in out["escenas"][-2:]], ["jambo", "neo"])
        self.assertEqual(out["escenas"][-1]["t"], "Sin créditos de uso.")
        self.assertEqual(M.validar(g, escenas, set(), set(), []), [])
        self.assertIn("Neo ya se ha quedado sin créditos de uso", M.comentario_fijado(g, "q"))


# --------------------------------------------------------------------------------------------- 2. padre de Rosa
class PadreDeRosa(unittest.TestCase):
    def setUp(self):
        aislar(self)

    def _con_padre(self, n=1, texto="Eso es del corazón, hija."):
        ep = ejemplo()
        cand = [i for i, e in enumerate(ep["escenas"]) if e["e"] == "gag" and e["h"] not in ("jambo", "neo")]
        idx = []
        for i in cand:   # nunca dos réplicas seguidas del mismo personaje (F3)
            if not idx or i - idx[-1] >= 2:
                idx.append(i)
        idx = idx[:n]
        self.assertEqual(len(idx), n)
        for i in idx:
            ep["escenas"][i].update({"h": "padre", "t": texto, "v": texto, "p": ["padre", "rosa"]})
        return ep

    def test_padre_es_personaje_valido_y_tiene_voz_gaspar(self):
        self.assertIn("padre", gg.PERSONAJES_VALIDOS)
        cfg = json.load(open(os.path.join(RAIZ, "equipo", "voz_gemini.json"), encoding="utf-8"))
        self.assertEqual(cfg["eleven_principal"]["voces"]["padre"]["id"], "nMvZRihyU408YNgNXHuX")
        self.assertEqual(FS.PADRE_VOZ_ID, "nMvZRihyU408YNgNXHuX")
        js = open(os.path.join(RAIZ, "render", "estudio", "src", "studio", "characters.js"), encoding="utf-8").read()
        self.assertRegex(js, r"\bpadre:\s*\{")

    def test_seseo_solo_en_las_replicas_del_padre(self):
        self.assertEqual(FS.sesear("Eso es de mi corazón, el vecino y la vergüenza"), "Eso es de mi corasón, el vesino y la vergüensa")
        self.assertEqual(FS.sesear(FS.sesear("corazón")), "corasón")   # idempotente
        escenas = copy.deepcopy(self._con_padre()["escenas"])
        FS.normalizar_padre(escenas)
        padre = next(e for e in escenas if e["h"] == "padre")
        self.assertIn("corasón", padre["t"])
        self.assertEqual(padre["v"], padre["t"])
        self.assertEqual(padre["p"], ["padre", "rosa"])
        self.assertTrue(padre["cast"]["rosa"]["detras"])   # Rosa habla escondida detrás de él

    def test_seseo_en_otro_personaje_se_rechaza(self):
        ep = self._con_padre()
        otro = next(e for e in ep["escenas"] if e["h"] == "felipe")
        otro["t"] = "Mi corasón no aguanta esto."
        self.assertTrue(any("seseo" in m for m in FS.validar_padre(ep["escenas"])))

    def test_el_padre_no_dice_mi_corazon_sino_del_corazon_ajeno(self):
        # 14/12/2026 (orden del dueño): «el padre no debe decir "eso es mi corazón"»: diagnostica el problema AJENO
        for malo in ("Eso es un problema de mi corasón.", "Me altera el corasón, hija.", "Mi corazón no aguanta esto.", "Ay, el corasón mío."):
            self.assertTrue(any("mi corasón" in m for m in FS.validar_padre(self._con_padre(texto=malo)["escenas"])), malo)
        for bueno in ("Eso es del corazón, hija.", "Lo tuyo es del corasón, hijo.", "Eso es del corasón, Felipe."):
            self.assertEqual([m for m in FS.validar_padre(self._con_padre(texto=bueno)["escenas"]) if "corasón" in m], [], bueno)
        self.assertEqual(FS.PADRE_FRASE, "del corasón")

    def test_el_padre_protagonista_puede_tener_hasta_cuatro_replicas(self):
        esc = self._con_padre(3)["escenas"]
        self.assertTrue(any("réplicas" in m for m in FS.validar_padre(esc)))
        self.assertEqual([m for m in FS.validar_padre(esc, FS.PADRE_MAX_REPLICAS_PROTAGONISTA) if "réplicas" in m], [])

    def test_maximo_dos_replicas_y_el_guion_pasa_con_el_padre(self):
        ep = self._con_padre(2)
        self.assertEqual([m for m in gg._validar(copy.deepcopy(ep)) if "padre" in m], [])
        self.assertTrue(any("réplicas" in m for m in FS.validar_padre(self._con_padre(3)["escenas"])))

    def test_padre_solo_tiene_voz_de_eleven(self):
        import reparto_eleven as RE
        ep = {"escenas": [{"h": "padre", "v": "Es de mi corasón."}]}
        self.assertTrue(RE.solo_eleven(ep))
        self.assertFalse(RE.solo_eleven({"escenas": [{"h": "rosa", "v": "hola"}]}))
        c = RE.config()
        rep, _, fijar = RE.decidir({"_reparto_voz": "gemini"}, ep, True, c=c)
        self.assertEqual((rep, fijar), ("eleven", True))   # nunca el respaldo de Gemini


# --------------------------------------------------------------------------------------------- 3. cabra
class CabraAutomatica(unittest.TestCase):
    def _escenas(self):
        return copy.deepcopy(ejemplo()["escenas"])

    def test_misma_semilla_mismo_resultado(self):
        a, b = self._escenas(), self._escenas()
        FS.cabra_auto("570_jambo_prueba", a); FS.cabra_auto("570_jambo_prueba", b)
        self.assertEqual([e.get("cabra") for e in a], [e.get("cabra") for e in b])

    def test_entre_uno_y_tres_cruces_con_adornos_distintos_y_solo_en_gags(self):
        vistos = set()
        for n in range(60):
            esc = self._escenas()
            FS.cabra_auto(f"{500 + n}_jambo_x", esc)
            cs = [e for e in esc if "cabra" in e]
            self.assertTrue(1 <= len(cs) <= 3, (n, len(cs)))
            self.assertTrue(all(e["e"] == "gag" for e in cs))
            adornos = [e["cabra"]["adorno"] for e in cs]
            self.assertEqual(len(set(adornos)), len(adornos))   # un adorno distinto en cada cruce
            self.assertTrue(set(adornos) <= set(FS.ADORNOS_CABRA))
            for e in cs:
                self.assertLessEqual((e["cabra"]["f1"] - e["cabra"]["f0"]) * 100, 96)
                self.assertIn(e["cabra"]["dir"], (1, -1))
            vistos.add(len(cs))
        self.assertEqual(vistos, {1, 2, 3})   # el reparto usa los tres tamaños

    def test_distinto_id_cambia_el_reparto_y_es_idempotente(self):
        a, b, c = self._escenas(), self._escenas(), self._escenas()
        FS.cabra_auto("570_jambo_a", a); FS.cabra_auto("571_jambo_b", b)
        self.assertNotEqual([e.get("cabra") for e in a], [e.get("cabra") for e in b])
        FS.cabra_auto("570_jambo_a", c); antes = copy.deepcopy(c)
        self.assertEqual(FS.cabra_auto("999_otra", c), [])   # ya tiene cabra: no se toca
        self.assertEqual(c, antes)

    def test_pase_fugaz_de_medio_segundo(self):
        """11/12/2026 (orden del dueño): «casi ni se vea, pero se vea». Pase de 0,5 s = 15 fotogramas a 30 fps, centrado en la ventana f0-f1."""
        self.assertEqual(FS.CABRA_DUR, 0.5)
        self.assertTrue(0.4 <= FS.CABRA_DUR <= 0.6)
        self.assertGreaterEqual(round(FS.CABRA_DUR * 30), 12)   # fotogramas suficientes para que se vea
        for d in (1.2, 2.0, 3.5, 6.0):   # la duración ya no depende de la escena (antes min(1,5; ventana))
            t0, dur = FS.cabra_tiempos({"f0": FS.CABRA_F0, "f1": FS.CABRA_F1}, d)
            self.assertEqual(dur, 0.5)
            self.assertGreaterEqual(t0, FS.CABRA_F0 * d - 0.01)
            self.assertLessEqual(t0 + dur, FS.CABRA_F1 * d + 0.01)   # el pase cabe en la ventana y va centrado
            self.assertAlmostEqual(t0 - FS.CABRA_F0 * d, FS.CABRA_F1 * d - (t0 + dur), delta=0.02)
        self.assertEqual(FS.cabra_tiempos({"f0": 0.0, "f1": 0.2}, 1.0), (0.0, 0.2))   # ventana más corta que el pase: usa la ventana

    def test_toda_escena_candidata_cabe_el_pase(self):
        """Con CABRA_MIN_PALABRAS palabras (≈ 1,6 s como mínimo) la ventana f0-f1 (92 % de la escena) es mucho mayor que el pase: ninguna escena queda sin hueco."""
        escena_min = FS.CABRA_MIN_PALABRAS / 2.5   # ≈ 2,5 palabras por segundo
        self.assertGreater((FS.CABRA_F1 - FS.CABRA_F0) * escena_min, 2 * FS.CABRA_DUR)

    def test_los_pilotos_conservan_su_cabra(self):
        esc = json.load(open(os.path.join(RAIZ, "cola", "903_piloto_c_sabias_que_chicles", "eps.json"), encoding="utf-8"))[0]["escenas"] \
            if os.path.isdir(os.path.join(RAIZ, "cola", "903_piloto_c_sabias_que_chicles")) else None
        if esc is None:
            self.skipTest("el piloto 903 ya no está en cola/")
        antes = copy.deepcopy(esc)
        FS.cabra_auto("cualquiera", esc)
        self.assertEqual(esc, antes)

    def test_nadie_habla_de_la_cabra(self):
        esc = self._escenas(); esc[2]["t"] = "Mira, una cabra con gafas."
        self.assertTrue(FS.validar_cabra(esc))
        self.assertIn("cabra", " ".join(gg._validar(dict(ejemplo(), escenas=esc))))

    def test_adornos_iguales_que_el_motor(self):
        js = open(os.path.join(RAIZ, "render", "estudio", "src", "studio", "characters.js"), encoding="utf-8").read()
        m = re.search(r"ADORNOS_CABRA\s*=\s*\[([^\]]*)\]", js)
        self.assertTrue(m, "no se encuentra ADORNOS_CABRA en characters.js")
        self.assertEqual(re.findall(r"[\"']([a-z_]+)[\"']", m.group(1)), FS.ADORNOS_CABRA)

    def test_montaje_pone_la_cabra_en_eps_json(self):
        g = ejemplo()
        escenas, _ = M.preparar(g)
        FS.cabra_auto("570_jambo_prueba", escenas)
        out = M.construir_guion(g, escenas)
        ep = M.construir_eps(out, out["escenas"], "570_jambo_prueba")[0]
        self.assertTrue(any("cabra" in e for e in ep["escenas"]))
        self.assertTrue(all("cabra" not in e for e in ep["escenas"] if e["e"] in ("gancho", "remate", "cierre", "pregunta")))


# --------------------------------------------------------------------------------------------- 4. «¿Sabías que?»
HECHO = {
    "id": "t_cajero", "estado": "verificado", "verificado_el": "2026-12-10",
    "dato": "El 27 de junio de 1967 se estrenó el primer cajero automático del mundo, en una sucursal de Barclays en Enfield: daba un billete de 10 libras por vez y el primero en sacar dinero fue el actor Reg Varney.",
    "cifras_permitidas": ["mil novecientos sesenta y siete", "veintisiete", "diez"],
    "fuentes": ["Barclays (archivo, 2017)", "Guinness World Records"],
}


def guion_sabias():
    esc = [
        ("gancho", "sindy", "¿Sabías que el primer cajero daba diez libras?", "grita", False),
        ("gag", "felipe", "Eso lo inventó mi cuñado. Lo vi en Tok Tok.", "chulea", False),
        ("gag", "neo", "Dato: veintisiete de junio de mil novecientos sesenta y siete, Enfield. Un billete de diez libras por vez.", "seco", False),
        ("gag", "sindy", "¿Y quién fue el primero en sacar dinero? Que me lo apunto.", "pregunta", False),
        ("gag", "neo", "Dato: el actor Reg Varney. Sacó un billete y se fue tan tranquilo.", "seco", False),
        ("gag", "felipe", "Yo saqué dinero y el cajero me pidió perdón por el saldo.", "sorpresa", True),
        ("gag", "sindy", "Será que tu saldo daba vergüenza ajena, Felipe, hijo mío.", "ironia", False),
        ("remate", "neo", "El cajero se estrenó en Enfield. El saldo de Felipe sigue sin estrenarse.", "seco", False),
        ("cierre", "neo", "Quien mira el saldo cada día, duerme peor.", "normal", False),
    ]
    escenas = [{"e": e, "h": h, "t": t, "emo": emo, "risa": risa, "p": [h, "felipe" if h != "felipe" else "sindy"]} for e, h, t, emo, risa in esc]
    return {"slug": "primer_cajero", "set": "salon3d", "hora": 19, "titulo_fijo": "EL PRIMER CAJERO AUTOMÁTICO DABA DIEZ LIBRAS",
            "moraleja": "Quien mira el saldo cada día, duerme peor.", "titular_post": "¿Sabías que el primer cajero automático daba solo diez libras por vez?",
            "resumen": "Neo cuenta cómo era el primer cajero automático y Felipe descubre que su saldo no estrena nada.",
            "hecho_id": "t_cajero", "pregunta_final": {"jambo": "Si el cajero me da vueltas, ¿me devuelve también el mareo?", "neo": "Sin créditos de uso."},
            "escenas": escenas}


class SabiasQue(unittest.TestCase):
    def setUp(self):
        aislar(self)
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        tope = mock.patch.object(FS, "SABIAS_MAX_VOZ", 108)   # guion de ejemplo largo, anterior al tope de 45 s (27/12/2026)
        tope.start()
        self.addCleanup(tope.stop)

    def test_tope_de_45_segundos(self):
        with mock.patch.object(FS, "SABIAS_MAX_VOZ", 80):
            self.assertIn("menos de 45 s", " ".join(gg._validar_sabias_que(guion_sabias(), HECHO)))

    def banco(self, hechos):
        ruta = os.path.join(self.tmp, "hechos.json")
        json.dump({"hechos": hechos}, open(ruta, "w", encoding="utf-8"))
        return ruta

    def test_guion_valido_pasa_y_sale_con_formato_y_fuentes(self):
        ep = guion_sabias()
        self.assertEqual(gg._validar_sabias_que(ep, HECHO), [])
        FS.aplicar_formato_sabias_que(ep, HECHO)
        self.assertEqual((ep["formato"], ep["casa_pos"], ep["casa_dur"]), ("sabias_que", 1, 0.7))
        self.assertEqual(ep["_fuentes"], HECHO["fuentes"])

    def test_estructura_se_rechaza_cuando_falta_algo(self):
        casos = {
            "gancho sin ¿Sabías que": lambda e: e["escenas"][0].update(t="Menudo cajero tenía este señor Barclays"),
            "gancho de más de 8 palabras": lambda e: e["escenas"][0].update(t="¿Sabías que el primer cajero automático daba solo diez libras por vez?"),
            "sin coletilla de Felipe": lambda e: e["escenas"][1].update(t="Eso lo inventó mi cuñado, seguro."),
            "Neo sin «Dato:»": lambda e: [x.update(t=x["t"].replace("Dato:", "Mira:")) for x in e["escenas"] if x["h"] == "neo"],
            "sin pregunta final": lambda e: e.pop("pregunta_final"),
            "respuesta de Neo distinta": lambda e: e["pregunta_final"].update(neo="Sin datos suficientes."),
            "sin hecho_id": lambda e: e.update(hecho_id="otro"),
            "sin titular_post": lambda e: e.pop("titular_post"),
            "sin risa": lambda e: [x.update(risa=False) for x in e["escenas"]],
            "moraleja larga": lambda e: e.update(moraleja="Quien mira el saldo cada día de su vida con mucho miedo, duerme peor."),
        }
        for nombre, mutar in casos.items():
            ep = guion_sabias(); mutar(ep)
            self.assertTrue(gg._validar_sabias_que(ep, HECHO), nombre)

    def test_cero_invencion_neo_no_dice_cifras_ajenas_al_hecho(self):
        ep = guion_sabias()
        ep["escenas"][4]["t"] = "Dato: el actor Reg Varney. Sacó cuarenta libras y se fue tan tranquilo."
        errs = " ".join(gg._validar_sabias_que(ep, HECHO))
        self.assertIn("cero invención", errs)
        self.assertIn("cuarenta", errs)

    def test_sin_hecho_verificado_no_hay_pieza(self):
        self.assertTrue(gg._validar_sabias_que(guion_sabias(), {"id": "t_cajero", "estado": "pendiente", "dato": "x"}))
        self.assertTrue(gg._validar_sabias_que(guion_sabias(), {**HECHO, "fuentes": ["solo una"]}))
        self.assertFalse(FS.hecho_valido({**HECHO, "verificado_el": ""}))

    def test_generador_sin_hechos_libres_no_llama_a_gemini(self):
        llamada = mock.Mock()
        pend = os.path.join(self.tmp, "pendientes"); tablon = os.path.join(self.tmp, "tablon.md")
        for banco in ([], [{**HECHO, "usado_en": "903_piloto"}]):
            with mock.patch.object(gg, "HECHOS", self.banco(banco)), mock.patch.object(gg, "PENDIENTES", pend), mock.patch.object(gg, "TABLON", tablon):
                self.assertEqual(gg.generar_sabias_que(llamada), 0)
        llamada.assert_not_called()
        self.assertFalse(os.path.isdir(pend) and os.listdir(pend))
        self.assertIn("no se genera pieza", open(tablon, encoding="utf-8").read())

    def test_generador_guarda_la_pieza_y_marca_el_hecho_como_usado(self):
        banco = self.banco([copy.deepcopy(HECHO)])
        pend = os.path.join(self.tmp, "pendientes"); tablon = os.path.join(self.tmp, "tablon.md")
        prompts = []
        def falso(prompt):
            prompts.append(prompt)
            return guion_sabias()
        with mock.patch.object(gg, "HECHOS", banco), mock.patch.object(gg, "PENDIENTES", pend), mock.patch.object(gg, "TABLON", tablon), \
                mock.patch.object(gg, "_marcar_pregunta"):
            self.assertEqual(gg.generar_sabias_que(falso), 0)
        self.assertEqual(len(prompts), 1)
        self.assertIn(HECHO["dato"], prompts[0])
        files = os.listdir(pend)
        self.assertEqual(len(files), 1)
        self.assertIn("sabias_que", files[0])
        g = json.load(open(os.path.join(pend, files[0]), encoding="utf-8"))
        self.assertEqual((g["formato"], g["_fuentes"]), ("sabias_que", HECHO["fuentes"]))
        self.assertEqual(json.load(open(banco, encoding="utf-8"))["hechos"][0]["usado_en"], files[0][:-5])
        self.assertEqual(FS.hechos_libres(FS.cargar_hechos(banco)), [])   # ya no hay libres: no se repite

    def test_generador_reintenta_con_los_motivos_y_si_sigue_mal_no_guarda(self):
        banco = self.banco([copy.deepcopy(HECHO)])
        pend = os.path.join(self.tmp, "pendientes"); tablon = os.path.join(self.tmp, "tablon.md")
        malo = guion_sabias(); malo["escenas"][4]["t"] = "Dato: sacó cuarenta libras."
        llamadas = []
        def falso(prompt):
            llamadas.append(prompt)
            return copy.deepcopy(malo)
        with mock.patch.object(gg, "HECHOS", banco), mock.patch.object(gg, "PENDIENTES", pend), mock.patch.object(gg, "TABLON", tablon):
            gg.generar_sabias_que(falso)
        self.assertEqual(len(llamadas), gg.RONDAS_CORRECCION + 1)
        self.assertIn("RECHAZADO", llamadas[1])
        self.assertFalse(os.path.isdir(pend) and os.listdir(pend))
        self.assertNotIn("usado_en", json.load(open(banco, encoding="utf-8"))["hechos"][0])

    def test_generador_como_maximo_uno_al_dia_y_sin_gastar_api_de_mas(self):
        """El Reloj lanza al Guionista 4 veces al día: la segunda pasada no pide nada aunque queden hechos libres."""
        banco = self.banco([copy.deepcopy(HECHO), {**copy.deepcopy(HECHO), "id": "t_otro", "dato": "Otro dato libre y verificado con seis palabras largas."}])
        pend = os.path.join(self.tmp, "pendientes"); tablon = os.path.join(self.tmp, "tablon.md")
        llamadas = []
        def falso(prompt):
            llamadas.append(prompt)
            return guion_sabias()
        with mock.patch.object(gg, "HECHOS", banco), mock.patch.object(gg, "PENDIENTES", pend), mock.patch.object(gg, "TABLON", tablon), \
                mock.patch.object(gg, "_marcar_pregunta"):
            self.assertEqual(gg.generar_sabias_que(falso), 0)
            self.assertEqual(gg.generar_sabias_que(falso), 0)      # misma jornada, con el guion aún en pendientes/
            nombre = os.listdir(pend)[0]
            os.makedirs(os.path.join(self.tmp, "procesados"))
            os.replace(os.path.join(pend, nombre), os.path.join(self.tmp, "procesados", nombre))   # el montaje lo mueve a procesados/
            self.assertEqual(gg.generar_sabias_que(falso), 0)      # y tampoco entonces
        self.assertEqual(len(llamadas), 1)
        self.assertEqual(len(FS.hechos_libres(FS.cargar_hechos(banco))), 1)   # el segundo hecho sigue libre para mañana

    def test_generador_sin_hechos_anota_el_tablon_una_sola_vez_al_dia(self):
        llamada = mock.Mock()
        pend = os.path.join(self.tmp, "pendientes"); tablon = os.path.join(self.tmp, "tablon.md")
        with mock.patch.object(gg, "HECHOS", self.banco([])), mock.patch.object(gg, "PENDIENTES", pend), mock.patch.object(gg, "TABLON", tablon):
            for _ in range(4):
                self.assertEqual(gg.generar_sabias_que(llamada), 0)
        llamada.assert_not_called()
        self.assertEqual(open(tablon, encoding="utf-8").read().count("no hay hechos verificados libres"), 1)

    def test_main_con_formato_desconocido(self):
        self.assertEqual(gg.main(["--formato", "otro"]), 2)

    def test_montaje_crea_carpeta_sabias_que_a_las_11_30(self):
        import datetime as dt
        banco = self.banco([{**HECHO, "usado_en": "x"}])
        ep = guion_sabias(); FS.aplicar_formato_sabias_que(ep, HECHO)
        raiz = os.path.join(self.tmp, "repo")
        pend = os.path.join(raiz, "equipo", "guiones_gemini", "pendientes")
        os.makedirs(pend); os.makedirs(os.path.join(raiz, "cola"))
        json.dump(ep, open(os.path.join(pend, "2026-12-11_sabias_que_primer_cajero.json"), "w", encoding="utf-8"))
        guiones = os.path.join(raiz, "equipo", "guiones_gemini")
        parches = [mock.patch.object(M, "RAIZ", raiz), mock.patch.object(M, "GUIONES", guiones), mock.patch.object(M, "PENDIENTES", pend),
                   mock.patch.object(M, "PROCESADOS", os.path.join(guiones, "procesados")), mock.patch.object(M, "DESCARTADOS", os.path.join(guiones, "descartados")),
                   mock.patch.object(M, "COLA", os.path.join(raiz, "cola")), mock.patch.object(FS, "HECHOS_SABIAS_QUE", banco),
                   mock.patch.object(M, "pre_entrega", return_value=([], []))]
        for p in parches:
            p.start(); self.addCleanup(p.stop)
        ahora = dt.datetime(2026, 12, 10, 20, 0, tzinfo=dt.timezone.utc)
        self.assertEqual(M.main(["--sin-voz", "--ahora", ahora.isoformat()]), 0)
        carpetas = os.listdir(os.path.join(raiz, "cola"))
        self.assertEqual(len(carpetas), 1, carpetas)
        self.assertRegex(carpetas[0], r"^\d{3}_sabias_que_primer_cajero$")
        d = os.path.join(raiz, "cola", carpetas[0])
        post = json.load(open(os.path.join(d, "post.json"), encoding="utf-8"))
        eps = json.load(open(os.path.join(d, "eps.json"), encoding="utf-8"))[0]
        self.assertEqual(M.madrid(M.fecha(post["cuando"])).strftime("%H:%M"), "11:30")
        self.assertEqual(post["_fuentes"], HECHO["fuentes"])
        self.assertTrue(post["texto"].startswith("¿Sabías que"))
        self.assertIn("Todo un mundo de apps, hecho para ti", post["texto"])
        self.assertEqual((eps["casa_pos"], eps["casa_dur"]), (1, 0.7))
        self.assertEqual([e["t"] for e in eps["escenas"][-2:]][1], "Sin créditos de uso.")
        self.assertEqual(eps["escenas"][-2]["h"], "jambo")
        self.assertTrue(any("cabra" in e for e in eps["escenas"]))

    def test_montaje_descarta_sabias_que_sin_hecho_en_el_banco(self):
        banco = self.banco([])
        ep = guion_sabias(); FS.aplicar_formato_sabias_que(ep, HECHO)
        with mock.patch.object(FS, "HECHOS_SABIAS_QUE", banco):
            escenas, _ = M.preparar(ep)
            motivos = M.validar_sabias_que(ep, escenas, set(), set(), [])
        self.assertTrue(any("sin dato verificado" in m for m in motivos))


if __name__ == "__main__":
    unittest.main()

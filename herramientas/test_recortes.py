#!/usr/bin/env python3
"""Pruebas de la lógica pura de los recortes (selección de tramos, alineación, calendario, topes, textos, interruptor).
Uso: python3 -m unittest herramientas/test_recortes.py   (desde la raíz del repo)"""
import datetime as dt
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recortes as R  # noqa: E402

M = R.MADRID


def d(y, mo, di, h=0, mi=0):
    return dt.datetime(y, mo, di, h, mi, tzinfo=M)


# escenas reales del capítulo 541 (tiempos medidos con Whisper sobre su mp4 final: 56,8 s)
ESC541 = [
    (0, "gancho", 0.0, 3.3, False), (1, "gag", 5.38, 9.38, False), (2, "gag", 10.16, 13.34, False), (3, "gag", 14.94, 19.32, False),
    (4, "gag", 19.84, 22.7, False), (5, "gag", 24.94, 32.1, False), (6, "gag", 33.26, 35.98, False), (7, "gag", 36.54, 40.36, True),
    (8, "remate", 41.5, 49.04, False), (9, "cierre", 49.64, 52.52, False)]
TOTAL541 = 56.8


def esc_de(filas):
    return [{"idx": i, "e": e, "h": "x", "texto": "escena %d" % i, "risa": r, "t0": a, "t1": b} for i, e, a, b, r in filas]


CFG = R.cargar_config(os.path.join(tempfile.gettempdir(), "no_existe_recortes.json"))   # valores por defecto


class Alineacion(unittest.TestCase):
    def test_alinea_en_el_mayor_silencio(self):
        textos = ["El termostato marca veinticinco grados", "Rosa tengo frio", "Eso lo arreglamos la semana que viene"]
        pal = [("El", 0.0, 0.2), ("termostato", 0.2, 0.7), ("marca", 0.7, 1.0), ("25", 1.0, 1.7), ("grados.", 1.7, 2.4),
               ("Rosa,", 5.4, 6.0), ("tengo", 6.1, 6.4), ("frío.", 6.4, 7.0),
               ("Eso", 7.8, 8.0), ("lo", 8.0, 8.2), ("arreglamos", 8.2, 8.9), ("la", 8.9, 9.0), ("semana", 9.0, 9.4), ("que", 9.4, 9.5), ("viene.", 9.5, 9.9)]
        a = R.alinear_escenas(textos, pal)
        self.assertEqual([(round(x["t0"], 1), round(x["t1"], 1)) for x in a], [(0.0, 2.4), (5.4, 7.0), (7.8, 9.9)])

    def test_palabra_mal_oida_no_mueve_el_limite(self):
        textos = ["Hola Rosa buenas tardes", "Illo el calorcito da vida"]
        pal = [("Hola", 0, .3), ("Rosa", .3, .6), ("buenas", .6, 1.0), ("tardes", 1.0, 1.4),
               ("Y", 3.0, 3.2), ("yo", 3.2, 3.4), ("el", 3.4, 3.5), ("calorcito", 3.5, 4.0), ("da", 4.0, 4.1), ("vida", 4.1, 4.5)]
        a = R.alinear_escenas(textos, pal)
        self.assertAlmostEqual(a[0]["t1"], 1.4)
        self.assertAlmostEqual(a[1]["t0"], 3.0)      # «Y yo» (mal oído «Illo») queda dentro de la escena 2: no se corta su palabra

    def test_sin_cobertura_no_se_alinea(self):
        self.assertIsNone(R.alinear_escenas(["uno dos tres cuatro cinco seis"], [("zzz", 0, 1), ("qqq", 1, 2)]))
        self.assertIsNone(R.alinear_escenas(["a b c", "d e f"], []))

    def test_escena_sin_voz_no_se_alinea(self):
        self.assertIsNone(R.alinear_escenas(["hola rosa", "adios felipe"], [("hola", 0, .3), ("rosa", .3, .6)]))


class Seleccion(unittest.TestCase):
    def setUp(self):
        self.esc = esc_de(ESC541)

    def test_puntos_de_corte_caen_en_silencios(self):
        for lo, hi in ((0, 2), (5, 7), (8, 9), (3, 4)):
            ini, fin = R.ventana_tiempos(self.esc, lo, hi, TOTAL541, CFG)
            self.assertLessEqual(ini, self.esc[lo]["t0"])
            if lo > 0:
                self.assertGreaterEqual(ini, self.esc[lo - 1]["t1"])      # nunca dentro de la réplica anterior
            self.assertGreaterEqual(fin, self.esc[hi]["t1"])
            if hi + 1 < len(self.esc):
                self.assertLessEqual(fin, self.esc[hi + 1]["t0"])         # nunca dentro de la réplica siguiente
            self.assertLessEqual(fin, TOTAL541 - R.PROMO_FINAL_S)          # nunca la promo final

    def test_golpe_con_risa_incluye_la_cola_de_la_risa(self):
        ini, fin = R.ventana_tiempos(self.esc, 7, 7, TOTAL541, CFG)
        self.assertGreater(fin, self.esc[7]["t1"] + 0.5)
        self.assertLessEqual(fin, self.esc[8]["t0"] - 0.1)

    # ---- versión exprés (04/12/2026): gancho + golpe del giro + remate (+ enseñanza si cabe), acaba en el remate
    FILAS7 = [(0, "gancho", 0.0, 3.0, False), (1, "gag", 5.0, 8.0, False), (2, "gag", 9.0, 13.0, True), (3, "remate", 14.0, 20.0, False),
              (4, "cierre", 21.0, 23.5, False), (5, "pregunta", 24.5, 29.0, False), (6, "pregunta", 30.0, 32.0, False)]

    def test_expres_es_gancho_golpe_remate_y_ensenanza(self):
        sel = R.elegir_tramos(self.esc, TOTAL541, CFG, slug="541_x")
        self.assertEqual(len(sel), 1)
        s = sel[0]
        self.assertEqual(s["tramo"], "expres")
        self.assertEqual(s["escenas"][0], 0)                               # abre con el gancho (título fijo desde el fotograma 0)
        self.assertEqual(s["ancla"], 7)                                    # el golpe con risa (guion antiguo, sin `giro`)
        self.assertEqual(s["escenas"][-2:], [8, 9])                        # remate de Neo + enseñanza: cabe
        self.assertEqual(self.esc[s["escenas"][-1]]["e"], "cierre")
        total = s["dur"] + CFG["tarjeta_s"]
        self.assertTrue(15.0 <= total <= 25.0, (s, total))
        self.assertAlmostEqual(s["dur"], sum(b - a for a, b in s["segmentos"]), places=2)

    def test_expres_prefiere_la_escena_marcada_como_giro(self):
        esc = esc_de(ESC541)
        for e in esc:
            e["giro"] = e["idx"] == 4
        s = R.elegir_tramos(esc, TOTAL541, CFG, slug="541_x")[0]
        self.assertEqual(s["ancla"], 4)
        self.assertIn(4, s["escenas"])
        self.assertNotIn(7, s["escenas"])

    def test_expres_sin_casa_sin_pregunta_y_sin_promo(self):
        esc = esc_de(self.FILAS7)
        s = R.elegir_tramos(esc, 36.0, CFG, slug="999_x")[0]
        self.assertFalse([i for i in s["escenas"] if esc[i]["e"] in ("pregunta", "promo")])
        ini, fin = s["segmentos"][0]
        self.assertEqual(ini, 0.0)
        self.assertLessEqual(fin, esc[0]["t1"] + 0.25)                     # el gancho va solo: no entra el plano de la casa que le sigue
        self.assertGreater(len(s["segmentos"]), 1)
        self.assertLessEqual(s["segmentos"][-1][1], esc[5]["t0"])          # acaba antes de la pregunta existencial
        self.assertLessEqual(s["fin"], 36.0 - R.PROMO_FINAL_S)

    def test_expres_cortes_en_silencio_y_escenas_seguidas_sin_corte(self):
        esc = esc_de(self.FILAS7)
        s = R.elegir_tramos(esc, 36.0, CFG, slug="999_x")[0]
        self.assertEqual(s["escenas"], [0, 2, 3, 4])
        self.assertEqual(len(s["segmentos"]), 2)                           # golpe + remate + enseñanza son seguidas: un solo tramo
        for ini, fin in s["segmentos"]:
            for e in esc:                                                  # ningún corte cae dentro de una réplica
                self.assertFalse(e["t0"] < ini < e["t1"], (ini, e))
                self.assertFalse(e["t0"] < fin < e["t1"], (fin, e))
        self.assertGreaterEqual(s["segmentos"][1][0], esc[1]["t1"])
        self.assertGreaterEqual(esc[2]["t0"] - s["segmentos"][1][0], 0.0)
        self.assertLessEqual(esc[2]["t0"] - s["segmentos"][1][0], 0.08 + 1e-6)   # entra pegado a la réplica: no arrastra el plano anterior

    def test_expres_no_corta_sin_silencio_suficiente(self):
        filas = list(self.FILAS7)
        filas[1] = (1, "gag", 5.0, 8.97, False)                            # 30 ms entre el golpe anterior y el golpe con risa
        esc = esc_de(filas)
        self.assertIsNone(R.ventana_expres(esc, 2, 2, 36.0, CFG))
        sel = R.elegir_tramos(esc, 36.0, CFG, slug="999_x")
        self.assertTrue(sel)
        self.assertNotEqual(sel[0]["segmentos"][1][0], 8.95)
        self.assertIn(1, sel[0]["escenas"])                                # entra por la escena anterior, donde sí hay silencio

    def test_expres_quita_la_ensenanza_si_no_cabe(self):
        filas = [(0, "gancho", 0.0, 4.0, False), (1, "gag", 6.0, 11.0, False), (2, "gag", 12.0, 17.0, True), (3, "remate", 19.0, 28.0, False),
                 (4, "cierre", 29.0, 33.0, False)]
        esc = esc_de(filas)
        s = R.elegir_tramos(esc, 40.0, CFG, slug="998_x")[0]
        self.assertEqual(s["escenas"][-1], 3)                              # acaba en el remate
        self.assertLessEqual(s["dur"] + CFG["tarjeta_s"], 25.0)

    def test_expres_una_por_episodio_y_tope_por_episodio(self):
        base = R.elegir_tramos(self.esc, TOTAL541, CFG, slug="541_x")
        self.assertEqual(R.elegir_tramos(self.esc, TOTAL541, CFG, hechos={base[0]["clave"]}, slug="541_x"), [])
        viejos = {"541_x:golpe:7", "541_x:gancho:0"}                       # con 2 recortes antiguos aún cabe la versión exprés (máx. 3)
        self.assertEqual(len(R.elegir_tramos(self.esc, TOTAL541, CFG, hechos=viejos, slug="541_x")), 1)
        self.assertEqual(R.elegir_tramos(self.esc, TOTAL541, CFG, hechos=viejos | {"541_x:remate:8"}, slug="541_x"), [])

    def test_agotados_antiguos_se_vuelven_a_mirar_una_vez(self):
        self.assertFalse(R.agotado_vigente(None))
        self.assertFalse(R.agotado_vigente({"motivo": "sin más tramos que sacar"}))
        self.assertTrue(R.agotado_vigente({"motivo": R.MOTIVO_SIN_EXPRES}))
        self.assertTrue(R.agotado_vigente({"motivo": "no se pudieron alinear las escenas con la voz"}))

    def test_sin_gancho_o_sin_remate_no_hay_expres(self):
        self.assertEqual(R.elegir_tramos(esc_de(ESC541[1:]), TOTAL541, CFG, slug="1_x"), [])
        self.assertEqual(R.elegir_tramos(esc_de(ESC541[:8]), TOTAL541, CFG, slug="1_x"), [])

    def test_episodio_demasiado_corto_no_da_tramos(self):
        filas = [(0, "gancho", 0.0, 2.0, False), (1, "remate", 3.0, 5.0, False), (2, "cierre", 6.0, 7.0, False)]
        self.assertEqual(R.elegir_tramos(esc_de(filas), 11.0, CFG, slug="1_x"), [])

    def test_intercalar_no_encadena_el_mismo_episodio(self):
        self.assertEqual(R.intercalar([["a1", "a2", "a3"], ["b1", "b2"]]), ["a1", "b1", "a2", "b2", "a3"])

    def test_ids_sin_jambo(self):
        i = R.id_recorte("541_jambo_termostato_invierno", "expres", 7)
        self.assertNotIn("jambo", i)
        self.assertTrue(i.startswith("rec541_expres7"))


class Calendario(unittest.TestCase):
    CAPS = [d(2026, 12, 1, 12, 40), d(2026, 12, 1, 14, 30), d(2026, 12, 1, 16, 30), d(2026, 12, 1, 19, 40), d(2026, 12, 1, 21, 30)]

    def minutos(self, t):
        return t.hour * 60 + t.minute

    def test_respeta_separaciones_y_tope(self):
        hs = R.huecos_del_dia(dt.date(2026, 12, 1), self.CAPS, [], CFG)
        self.assertGreaterEqual(len(hs), 4)
        self.assertLessEqual(len(hs), CFG["tope_dia"])
        for h in hs:
            for c in self.CAPS:
                self.assertGreaterEqual(abs(self.minutos(h) - self.minutos(c)), CFG["separacion_capitulo_min"])
        for a, b in zip(hs, hs[1:]):
            self.assertGreaterEqual((b - a).total_seconds() / 60, CFG["separacion_min"])
            self.assertTrue(CFG["hora_inicio"] <= a.strftime("%H:%M") <= CFG["hora_fin"])

    def test_contando_los_ya_existentes_no_pasa_del_tope(self):
        previos = [d(2026, 12, 1, 10, 0), d(2026, 12, 1, 15, 30)]
        nuevos = R.huecos_del_dia(dt.date(2026, 12, 1), self.CAPS, previos, CFG)
        self.assertLessEqual(len(nuevos) + 2, CFG["tope_dia"])
        for n in nuevos:
            for p in previos:
                self.assertGreaterEqual(abs((n - p).total_seconds()) / 60, CFG["separacion_min"])

    def test_prefiere_la_franja_que_mas_rinde(self):
        pesos = R.pesos_franja("- franja_hora = noche(18-23): N=9, 1.42 vistas/h (1.76× la media), 0.0 comentarios\n- franja_hora = mañana(8-12): N=3, 0.3 vistas/h (0.3× la media)")
        self.assertEqual(pesos[(18, 23)], 1.76)
        cfg = dict(CFG, tope_dia=1)
        h = R.huecos_del_dia(dt.date(2026, 12, 1), [], [], cfg, pesos)[0]
        self.assertGreaterEqual(h.hour, 18)

    def test_calendario_respeta_antelacion_y_fecha_fin(self):
        ahora = d(2026, 12, 1, 10, 0).astimezone(dt.timezone.utc)
        cfg = dict(CFG, fecha_fin="2026-12-02", horizonte_dias=5)
        cal = R.calendario(ahora, cfg, self.CAPS, [])
        self.assertTrue(cal)
        self.assertGreaterEqual(min(c[0] for c in cal), ahora + dt.timedelta(minutes=CFG["antelacion_min"]))
        self.assertLessEqual(max(c[0] for c in cal).astimezone(M).date(), dt.date(2026, 12, 2))
        self.assertEqual(cal, sorted(cal, key=lambda x: x[0]))

    def test_dia_sin_capitulos_conocidos_usa_los_huecos_habituales(self):
        cs = R.capitulos_conocidos(dt.date(2026, 12, 4), [], CFG)
        horas = {c.strftime("%H:%M") for c in cs}
        self.assertTrue({"08:30", "11:30", "13:40", "16:30", "19:40", "21:30"} <= horas)   # parrilla 10/12/2026 (las de Jambo + ¿Sabías que? + la promo de plan.json)
        self.assertFalse({"12:40", "14:30"} & horas)

    def test_nunca_un_recorte_en_la_hora_de_un_capitulo(self):
        cs = R.capitulos_conocidos(dt.date(2026, 12, 4), [], CFG)
        for h in R.huecos_del_dia(dt.date(2026, 12, 4), cs, [], CFG):
            for c in cs:
                self.assertGreaterEqual(abs((h - c).total_seconds()) / 60, CFG["separacion_capitulo_min"])

    def test_repartir_y_redes(self):
        self.assertEqual(R.repartir(5, 2), [1, 3])
        self.assertEqual(R.repartir(4, 0), [])
        total = {"youtube": 0, "facebook": 0, "tiktok": 0}
        for k in range(5):
            r = R.redes_del_hueco(k, 5, CFG)
            for red in total:
                total[red] += int(r[red])
        self.assertEqual(total, {"youtube": 2, "facebook": 2, "tiktok": 4})
        self.assertEqual(R.redes_del_hueco(0, 5, dict(CFG, redes_max_dia={"youtube": 0, "facebook": 0, "tiktok": 0})), {"youtube": False, "facebook": False, "tiktok": False})


class Topes(unittest.TestCase):
    def test_cupo_de_recortes_deja_sitio_a_los_capitulos(self):
        self.assertTrue(R.hay_cupo_recorte(1, 4, 1))
        self.assertFalse(R.hay_cupo_recorte(3, 4, 1))     # quedaría 0 para el capítulo que falta
        self.assertFalse(R.hay_cupo_recorte(4, 4, 0))
        self.assertTrue(R.hay_cupo_recorte(0, 6, 5))

    def test_recortes_de_tiktok_hoy(self):
        ahora = d(2026, 12, 1, 18, 0).astimezone(dt.timezone.utc)
        env = {"rec541_golpe5_x": {"enviado": "2026-12-01T08:00:00.000Z"}, "rec539_x": {"enviado": "2026-11-30T08:00:00.000Z"},
               "541_jambo_x": {"enviado": "2026-12-01T08:00:00.000Z"}}
        self.assertEqual(R.recortes_tiktok_hoy(env, ahora), 1)


class Textos(unittest.TestCase):
    BASE = json.load(open(os.path.join(R.RAIZ, "publicados", "541_jambo_termostato_invierno", "post.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(R.RAIZ, "publicados", "541_jambo_termostato_invierno", "post.json")) else {
            "texto": "Cuando ponen la calefacción a escondidas\nMándaselo a quien lleva las cuentas de tu casa.\n¿Quién?\n#economiadomestica #humornegro #serieeljambo\n"
                     "Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso → https://x/solicitar?app=a&src=instagram\n"
                     "Humor negro de ficción; los personajes son inventados. Voz y personajes generados por IA\n\nMúsica: biblioteca Pixabay",
            "youtube": {"descripcion": "Humor negro. Pide tu prueba gratuita\nBy Neogest Lab", "etiquetas": ["humornegro"]}, "facebook": {"texto": "x\nCompártelo con alguien 😂", "comentario": "c"}}
    INFO = {"titulo_fijo": "CUANDO PONEN LA CALEFACCIÓN A ESCONDIDAS", "promesa": "¿Quién ha encendido la caldera saltándose el racionamiento de Rosa?",
            "pregunta": "¿Por qué el gato cae siempre de pie?", "ensenanza": "Ahorrar en casa exige cerrar las ventanas.",
            "cita": "¡El Piezas saca el tubo pa calentar el patio! ¡Que lo resuelva Neo!"}

    def post_de(self, tramo):
        tx = R.textos_recorte(tramo, self.INFO, self.BASE)
        return {"texto": tx["texto"], "youtube": tx["youtube"], "facebook": tx["facebook"]}, tx

    def test_saltos_de_linea_literales_se_rechazan(self):   # 05/12/2026: rec557 salió con «\n» escritos como dos caracteres
        post, _ = self.post_de(R.PRIORIDAD[0])
        self.assertEqual(R.problemas_texto(post), [])
        malo = dict(post, texto=post["texto"].replace("\n", "\\n"))
        self.assertTrue(any("literales" in m for m in R.problemas_texto(malo)))

    def test_textos_validos_y_distintos(self):
        textos = set()
        for t in R.PRIORIDAD:
            post, tx = self.post_de(t)
            self.assertEqual(R.problemas_texto(post), [], t)
            textos.add(tx["texto"])
            self.assertNotIn("oraleja", json.dumps(tx, ensure_ascii=False))
            self.assertIn("Episodio completo en el perfil", tx["texto"])
            self.assertIn("src=instagram", tx["texto"])
        self.assertEqual(len(textos), 1)

    def test_el_texto_se_vale_solo(self):
        """1.ª línea = título fijo; 2.ª = «Mándaselo a …» del ámbito; «Episodio completo en el perfil» ya no es el reclamo; sin «Así empieza»."""
        post, tx = self.post_de("expres")
        lineas = tx["texto"].split("\n")
        self.assertEqual(lineas[0], "Cuando ponen la calefacción a escondidas")
        self.assertTrue(lineas[1].startswith("Mándaselo a "), lineas[1])
        self.assertNotIn("Episodio completo", lineas[0] + lineas[1])
        self.assertTrue(lineas[2].startswith("¿"))
        todo = json.dumps(tx, ensure_ascii=False)
        for vetado in ("Así empieza", "El golpe", "La respuesta de Neo", "La pregunta de Sindy"):
            self.assertNotIn(vetado, todo)
        fb = tx["facebook"]["texto"].split("\n")
        self.assertEqual(fb[0], lineas[0])
        self.assertNotIn("Episodio completo", fb[1])
        self.assertEqual(R.titulo_youtube("expres", self.INFO), "Cuando ponen la calefacción a escondidas #Shorts")

    def test_corregir_post_no_pone_el_episodio_completo_de_reclamo(self):
        post, _ = self.post_de("expres")
        post["texto"] = post["texto"].replace(" Episodio completo en el perfil.", "")
        nuevo, cambios = R.corregir_post(post)
        lineas = nuevo["texto"].split("\n")
        self.assertTrue(lineas[1].startswith("Mándaselo"))
        self.assertIn("Episodio completo en el perfil", nuevo["texto"])
        self.assertTrue(cambios)

    def test_titulo_youtube_45_mas_shorts(self):
        for t in R.PRIORIDAD:
            titulo = R.titulo_youtube(t, self.INFO)
            self.assertTrue(titulo.endswith(" #Shorts"))
            self.assertLessEqual(len(titulo[:-len(" #Shorts")]), 45)
        largo = dict(self.INFO, titulo_fijo="CUANDO EL CUÑADO ARREGLA LA CISTERNA CON CINTA AMERICANA Y SALIVA")
        self.assertLessEqual(len(R.titulo_youtube("golpe", largo)) - 8, 45)

    def test_titulo_sin_emoji_y_valido(self):
        for t in R.PRIORIDAD:
            titulo = R.titulo_youtube(t, self.INFO)
            self.assertFalse(R.EMOJI.search(titulo), titulo)
            self.assertEqual(R.titulo_valido(titulo), (True, ""), titulo)

    def test_titulo_caso_real_rec542(self):
        """Regresión: «Te montas balneario y culpas a las nubes.» 😂 pasaba el filtro viejo (45 con emoji) y Calidad lo rechazaba."""
        viejo = "«Te montas balneario y culpas a las nubes.» 😂 #Shorts"
        self.assertFalse(R.titulo_valido(viejo)[0])
        post = {"texto": "x", "youtube": {"titulo": viejo}}
        self.assertTrue(any("título de YouTube" in p for p in R.problemas_texto(post)))
        nuevo, cambios = R.corregir_post(post)
        self.assertEqual(nuevo["youtube"]["titulo"], "«Te montas balneario y culpas a las nubes» #Shorts")
        self.assertTrue(cambios)

    def test_acortar_titulo_limpio(self):
        t = R.acortar_titulo("Así empieza: el cuñado arregla la cisterna con cinta americana y saliva 😂 #Shorts")
        self.assertLessEqual(len(t), 45)
        self.assertNotIn("😂", t)
        self.assertNotIn("#", t)
        self.assertNotIn(t.split()[-1].lower(), R.COLGANTES)          # sin «…con»/«…y» colgando
        self.assertTrue("Así empieza: el cuñado arregla la cisterna con cinta americana y saliva".startswith(t))   # corte en palabra entera
        self.assertEqual(R.acortar_titulo("Hola mundo de la."), "Hola mundo de la")   # no recorta si cabe
        self.assertEqual(R.acortar_titulo("a" * 60), "a" * 45)                         # sin espacios: corte duro, nunca vacío
        self.assertFalse(R.acortar_titulo("«" + "palabra " * 10).startswith("«"))     # sin comillas sin cerrar

    def test_titulo_valido_motivos(self):
        self.assertFalse(R.titulo_valido("Sin sufijo")[0])
        self.assertFalse(R.titulo_valido("Con emoji 😂 #Shorts")[0])
        self.assertFalse(R.titulo_valido("x" * 46 + " #Shorts")[0])
        self.assertTrue(R.titulo_valido("x" * 45 + " #Shorts")[0])
        self.assertFalse(R.titulo_valido("Neo y la IA #Shorts")[0])
        self.assertFalse(R.titulo_valido("La respuesta de #Shorts")[0])      # frase a medias

    def test_corregir_post_autoarregla_y_valida(self):
        post, _ = self.post_de("golpe")
        post["texto"] = post["texto"].replace("Pide tu prueba gratuita", "Prueba").replace("#humornegro #serieeljambo", "#a #b #c #d #e #f #g")
        post["texto"] = "\n".join(l for l in post["texto"].split("\n") if "Humor negro de ficción" not in l)
        post["youtube"]["titulo"] = "Título larguísimo que no cabe en los cuarenta y cinco caracteres 👀 #Shorts"
        self.assertTrue(R.problemas_texto(post))
        nuevo, cambios = R.corregir_post(post)
        self.assertEqual(R.problemas_texto(nuevo), [], R.problemas_texto(nuevo))
        self.assertGreaterEqual(len(cambios), 3)
        self.assertEqual(R.corregir_post(nuevo)[1], [])                  # idempotente

    def test_lo_irreparable_se_descarta(self):
        post, _ = self.post_de("golpe")
        post["texto"] += "\nLa moraleja es ahorrar"
        nuevo, _ = R.corregir_post(post)
        self.assertTrue(R.problemas_texto(nuevo))                        # construir_post lanza y la pieza no entra en cola

    def test_rescate_solo_de_texto(self):
        ahora = d(2026, 11, 30, 21, 0)
        post, _ = self.post_de("golpe")
        post.update({"tipo": "recorte", "recorte": {}, "cuando": "2026-12-01T10:00:00+01:00"})
        post["youtube"]["titulo"] = "«Te montas balneario y culpas a las nubes.» 😂 #Shorts"
        cal = {"aprobado": False, "nota": 82, "motivos": ["Título de YouTube supera el límite"],
               "como_arreglarlo": "CREADOR: solo tocar el título. No hace falta re-renderizar."}
        self.assertTrue(R.rescatable(post, cal, ahora)[0])
        self.assertFalse(R.rescatable(post, dict(cal, como_arreglarlo="elegir un tramo distinto"), ahora)[0])      # pide vídeo
        self.assertFalse(R.rescatable(post, dict(cal, aprobado=True, nota=93), ahora)[0])
        self.assertFalse(R.rescatable(post, dict(cal, aprobado_por="dueño"), ahora)[0])
        self.assertFalse(R.rescatable(dict(post, cuando="2026-11-30T10:00:00+01:00"), cal, ahora)[0])             # `cuando` pasado

    def test_hook_en_pantalla(self):
        self.assertEqual(R.hook_en_pantalla("expres", self.INFO), "")     # el gancho ya trae el título fijo del episodio desde el fotograma 0

    def test_detecta_textos_prohibidos(self):
        post, _ = self.post_de("golpe")
        post["texto"] += "\nMoraleja: ahorra"
        self.assertTrue(R.problemas_texto(post))


class Union(unittest.TestCase):
    """Pegado de los tramos (filtros de ffmpeg, sin ejecutar ffmpeg)."""

    def test_tramos_a_fotograma_entero(self):
        import recortes_video as V
        segs = V.tramos_de({"segmentos": [[0.0, 3.22], [8.92, 23.72]]})
        for a, b in segs:
            self.assertAlmostEqual(a * 30, round(a * 30), places=2)
            self.assertAlmostEqual(b * 30, round(b * 30), places=2)
        self.assertEqual(V.tramos_de({"ini": 1.0, "fin": 2.0}), [(1.0, 2.0)])   # un solo tramo (formato antiguo)

    def test_fundidos_cortos_en_cada_union_y_titulo_desde_el_fotograma_0(self):
        import recortes_video as V
        segs = [(0.0, 3.2), (9.0, 14.0), (20.0, 27.0)]
        fa, fv, dur = V.filtros_union(segs, 1.6, 50.0)
        self.assertAlmostEqual(dur, 15.2)
        self.assertTrue(0.03 <= R.FUNDIDO_UNION_S <= 0.06)
        partes = fa.split(";")
        self.assertEqual(len(partes), 5)                                   # 3 tramos + música de la tarjeta + concat
        self.assertIn("afade=t=out:st=3.1600:d=0.04", partes[0])           # sale del gancho con fundido de 40 ms
        self.assertIn("afade=t=in:st=0:d=0.04", partes[1])                 # entra en el golpe con fundido de 40 ms
        self.assertIn("afade=t=out:st=4.9600:d=0.04", partes[1])
        self.assertIn("afade=t=in:st=0:d=0.04", partes[2])
        self.assertIn("concat=n=4:v=0:a=1[a]", partes[4])
        self.assertIn("trim=start=0.3000:end=3.2000", fv[0])               # salta el fundido de entrada del título…
        self.assertIn("tpad=start_duration=0.3000:start_mode=clone", fv[0])   # …repitiendo el fotograma con el título entero
        self.assertNotIn("tpad", fv[1])
        self.assertIn("concat=n=3:v=1:a=0[vc]", fv[-1])


class Interruptor(unittest.TestCase):
    AHORA = d(2026, 12, 3, 12, 0).astimezone(dt.timezone.utc)

    def test_apagado_no_genera(self):
        ok, motivo = R.toca_generar(self.AHORA, dict(CFG, activo=False), [])
        self.assertFalse(ok)
        self.assertIn("apagado", motivo)
        self.assertFalse(R.publicacion_permitida(dict(CFG, activo=False)))

    def test_fecha_fin(self):
        self.assertFalse(R.toca_generar(self.AHORA, dict(CFG, fecha_fin="2026-12-02"), [])[0])
        self.assertTrue(R.toca_generar(self.AHORA, dict(CFG, fecha_fin="2026-12-03"), [])[0])
        self.assertTrue(R.dentro_de_fechas(dict(CFG, fecha_fin=None), self.AHORA))

    def test_con_colchon_no_genera(self):
        cola = [("x%d" % i, {}, self.AHORA + dt.timedelta(hours=3 + i)) for i in range(8)]
        self.assertFalse(R.toca_generar(self.AHORA, dict(CFG, fecha_fin=None), cola)[0])
        self.assertTrue(R.toca_generar(self.AHORA, dict(CFG, fecha_fin=None), cola[:2])[0])

    def test_config_rota_deja_valores_por_defecto(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write("{no es json")
        self.assertTrue(R.cargar_config(f.name)["activo"])
        os.unlink(f.name)

    def test_config_del_repo_es_valida(self):
        cfg = R.cargar_config()
        self.assertIn(cfg["activo"], (True, False))
        self.assertGreaterEqual(cfg["tope_dia"], 1)
        self.assertEqual(cfg["duracion_total_s"], [15.0, 25.0])


class Publicador(unittest.TestCase):
    def test_los_capitulos_se_miran_antes_que_los_recortes(self):
        sys.path.insert(0, os.path.dirname(R.RAIZ + "/publicar_gh.py"))
        import publicar_gh as P
        piezas = [(1, "a", {"tipo": "recorte"}), (2, "b", {"tipo": "reel"}), (3, "c", {"tipo": "recorte"}), (4, "d", {"tipo": "reel"})]
        self.assertEqual([p[1] for p in P.capitulos_primero(piezas)], ["b", "d", "a", "c"])


if __name__ == "__main__":
    unittest.main()


class TestSinVoces(unittest.TestCase):
    def _cfg(self, estado):
        import tempfile
        d = tempfile.mkdtemp()
        ruta = os.path.join(d, "estado.json")
        with open(ruta, "w") as f:
            json.dump(estado, f)
        # control propio de la prueba (no el equipo/control/recortes.json real: un cambio de topes del dueño no debe poner las pruebas en rojo)
        control = os.path.join(d, "recortes.json")
        with open(control, "w") as f:
            json.dump({"tope_dia": 2, "por_episodio_max": 1, "redes_max_dia": {"youtube": 1, "facebook": 1, "tiktok": 2},
                       "sin_voces": {"_nota": "x", "tope_dia": 5, "por_episodio_max": 3, "redes_max_dia": {"youtube": 2, "facebook": 2, "tiktok": 4}}}, f)
        return R.cargar_config(control, ruta)

    def test_con_voces_usa_topes_normales(self):
        c = self._cfg({"semaforo": "VERDE", "reserva": {"aprobadas": 3}})
        self.assertEqual((c["tope_dia"], c["por_episodio_max"]), (2, 1))
        self.assertEqual(c["redes_max_dia"]["tiktok"], 2)

    def test_estado_ausente_o_roto_cuenta_como_con_voces(self):
        self.assertFalse(R.sin_voces(os.path.join(tempfile.gettempdir(), "no_existe_estado.json")))
        self.assertEqual(self._cfg({"semaforo": None, "reserva": "roto"})["tope_dia"], 2)

    def test_la_config_del_repo_trae_el_modo_sin_voces(self):
        sv = R.leer_json(R.CONTROL, {}).get("sin_voces")
        self.assertIsInstance(sv, dict)
        self.assertGreaterEqual(int(sv["tope_dia"]), 1)

    def test_sin_voces_sube_los_topes(self):
        for e in ({"semaforo": "ROJO", "reserva": {"aprobadas": 2}}, {"semaforo": "AMARILLO", "reserva": {"aprobadas": 0}}):
            c = self._cfg(e)
            self.assertEqual((c["tope_dia"], c["por_episodio_max"]), (5, 3))
            self.assertEqual(c["redes_max_dia"]["tiktok"], 4)

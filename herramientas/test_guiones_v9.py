"""Pruebas de los guiones v9 (11/12/2026): gancho, hilo, humor, guiños de país, personas reales y lecciones de retención.
Sin red ni API. Los guiños y las personas reales endurecen lo existente: nada de esto toca a los guiones anteriores (sin `_guion_v9`)."""
import copy
import glob
import json
import os
import sys
import tempfile
import unittest
import formato_serie as FSE
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autocritica_gemini as AC
import fixtures_guion_v9 as F
import guino_pais as GP
import guionista_gemini as G
import hilo_guion as HG

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP_SIN, CAP_MX = 902, 907   # 902: no toca guiño; 907: toca México (pesos por defecto); 908 también toca México → rota a otro país
SIN_ARCHIVO = os.path.join(tempfile.gettempdir(), "no_existe_audiencia_paises.json")


def sin_entorno(f):
    """Aísla la prueba del repo: sin equipo/audiencia_paises.json y sin guiones previos que condicionen «el país anterior»."""
    def w(*a, **k):
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]):
            return f(*a, **k)
    w.__name__ = f.__name__
    return w


def sustituir(g, indice, texto):
    g["escenas"][indice]["t"] = texto
    return g


class Gancho(unittest.TestCase):
    def test_el_guion_de_ejemplo_pasa_todo(self):
        self.assertEqual(HG.comprobar(F.guion_v9()), [])
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]), \
                mock.patch.object(FSE, "PADRE_FRECUENCIA", 0):   # 13/12/2026: el padre es obligatorio por código; este test no lo mide
            self.assertEqual(G._validar(F.guion_v9()), [])

    def test_gancho_con_saludo_o_preambulo(self):
        for t in ("Hola, ¿qué tal? ¡Cien euros de luz!", "Resulta que llegan cien euros de luz.", "A ver, ¿esto qué es? Cien euros."):
            m = HG.comprobar_gancho(sustituir(F.guion_v9(), 0, t))
            self.assertTrue(any("saludo o preámbulo" in x for x in m), t)

    def test_gancho_demasiado_largo_o_corto(self):
        m = HG.comprobar_gancho(sustituir(F.guion_v9(), 0, "¡Cien euros de luz de un garaje que no tenemos ni conocemos!"))
        self.assertTrue(any("palabras" in x for x in m))
        m = HG.comprobar_gancho(sustituir(F.guion_v9(), 0, "¡Euros!"))
        self.assertTrue(any("palabras" in x for x in m))

    def test_gancho_con_queja_suelta_no_es_conflicto(self):
        m = HG.comprobar_gancho(sustituir(F.guion_v9(), 0, "¡Qué frío hace aquí!"))
        self.assertTrue(any("conflicto concreto" in x for x in m))
        # un suceso concreto de 5+ palabras sí vale aunque no lleve cifra
        self.assertEqual(HG.comprobar_gancho(sustituir(F.guion_v9(), 0, "¡El techo del portal se cae a pedazos!")), [])

    def test_titulo_fijo_cuando_y_con_situacion(self):
        for tf in ("Garaje", "Luz de un garaje fantasma", "Mi vecino cobra la luz"):
            g = F.guion_v9(); g["titulo_fijo"] = tf
            self.assertTrue(HG.comprobar_gancho(g), tf)
        g = F.guion_v9(); g["titulo_fijo"] = "El grupo de vecinos arde por un sillón"
        self.assertEqual(HG.comprobar_gancho(g), [])

    def test_los_ya_aprobados_publicados_no_dan_falsos_rechazos(self):
        """Calibración contra el repo: el gancho v9 no puede rechazar episodios del formato vigente ya publicados (≥ 90 % pasan)."""
        rutas = glob.glob(os.path.join(RAIZ, "publicados", "*jambo*", "guion.json"))
        buenos = tot = 0
        for r in rutas:
            g = json.load(open(r, encoding="utf-8"))
            if not (g.get("promesa") and g.get("titulo_fijo") and len(g.get("escenas") or []) >= 6):
                continue
            g["_guion_v9"] = True
            tot += 1
            buenos += not HG.comprobar_gancho(g)
        if tot < 10:
            self.skipTest("pocos episodios publicados en este checkout")
        self.assertGreaterEqual(buenos / tot, 0.9, f"{buenos}/{tot}")

    def test_guiones_anteriores_no_se_tocan(self):
        g = sustituir(F.guion_v9(), 0, "Hola, hoy os cuento algo.")
        g.pop("_guion_v9")
        self.assertEqual(HG.comprobar(g), [])
        self.assertEqual(GP.comprobar(g), [])
        self.assertEqual(AC._comprobaciones_v9(g), [])
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]):
            m = G._validar(g)
        self.assertFalse(any("v9" in x for x in m))


class Hilo(unittest.TestCase):
    def test_remate_sin_la_palabra_clave(self):
        g = sustituir(F.guion_v9(), 8, "Dato: la factura llegó un martes. Rosa pagó todo y no dijo nada.")
        self.assertTrue(any("remate" in x and "HILO" in x for x in HG.comprobar_hilo(g)))

    def test_giro_sin_nada_de_la_premisa(self):
        g = sustituir(F.guion_v9(), 5, "Mi primo vende melones en Sevilla y me debe dinero.")
        self.assertTrue(any("giro" in x and "HILO" in x for x in HG.comprobar_hilo(g)))

    def test_personaje_nuevo_en_el_ultimo_tercio(self):
        g = F.guion_v9()
        g["escenas"][7]["h"] = "padre"
        g["escenas"][7]["t"] = "¡Eso es un problema de mi corasón! ¡Felipe vende helados con la luz!"
        self.assertTrue(any("personaje nuevo" in x for x in HG.comprobar_hilo(g)))

    def test_premisa_obligatoria_y_ligada_al_titulo(self):
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]):
            g = F.guion_v9(); g.pop("premisa_una_frase")
            self.assertTrue(any("premisa_una_frase" in x for x in G._validar(g)))
            g = F.guion_v9(); g["premisa_una_frase"] = "Los vecinos discuten sobre melones y sandías durante todo el verano pasado."
            self.assertTrue(any("premisa_una_frase no comparte" in x for x in G._validar(g)))

    def test_el_giro_tiene_que_ser_la_risa(self):
        g = F.guion_v9(); g["escenas"][5].pop("risa")
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]):
            self.assertTrue(any("giro" in x and "risa" in x for x in G._validar(g)))

    def test_primer_golpe_de_risa_antes_de_36_palabras(self):
        g = F.guion_v9()
        g["escenas"][2].pop("risa")
        g["golpes_humor_negro"][0]["escena"] = 8   # el humor negro solo en el remate y el golpe 9: ninguna risa en las primeras 36 palabras
        g["golpes_humor_negro"][0]["frase"] = "Sindy: ¡Felipe Lotas vende helados con tu luz, Rosa!"[8:]
        g["golpes_humor_negro"][1]["escena"] = 9
        g["escenas"][5]["risa"] = True
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]):
            m = G._validar(g)
        self.assertTrue(any("antes de las 36 palabras" in x for x in m), m)


class Guinos(unittest.TestCase):
    def test_frecuencia_cercana_a_uno_de_cada_cuatro_y_determinista(self):
        toca = [c for c in range(1, 801) if GP.toca_guino(c)]
        self.assertTrue(0.20 <= len(toca) / 800 <= 0.30, len(toca))
        self.assertEqual(toca, [c for c in range(1, 801) if GP.toca_guino(c)])   # mismo resultado siempre: no depende del azar
        self.assertFalse(GP.toca_guino(None))
        self.assertFalse(GP.toca_guino("x"))

    def test_nunca_el_mismo_pais_seguido(self):
        w = dict(GP.PESOS_DEFECTO)
        prev, vistos = None, []
        for c in range(1, 600):
            p = GP.pais_de(c, prev, w)
            if p:
                self.assertNotEqual(p, prev, f"capítulo {c}")
                prev = p
                vistos.append(p)
        self.assertGreater(len(set(vistos)), 1)
        # 907 y 908 tocan los dos y a los dos les cae México por hash: el segundo rota
        self.assertEqual(GP.pais_de(907, None, w), "MX")
        self.assertEqual(GP.pais_de(908, None, w), "MX")
        self.assertNotEqual(GP.pais_de(908, "MX", w), "MX")

    def test_reparto_en_proporcion_a_los_pesos(self):
        w = {"MX": 20.7, "AR": 10.0, "CL": 6.5, "CO": 6.4}
        cuenta = {}
        for c in range(1, 4001):
            p = GP.pais_de(c, None, w)
            if p:
                cuenta[p] = cuenta.get(p, 0) + 1
        total = sum(cuenta.values())
        for k, v in w.items():
            self.assertAlmostEqual(cuenta[k] / total, v / sum(w.values()), delta=0.04, msg=k)

    def test_pesos_por_defecto_y_fichero_tolerante(self):
        self.assertEqual(GP.pesos(SIN_ARCHIVO), GP.PESOS_DEFECTO)
        with tempfile.TemporaryDirectory() as d:
            r = os.path.join(d, "a.json")
            casos = [
                ({"paises": {"MX": 23.6, "AR": 10.9, "ES": 5.1, "US": 4.1}}, {"MX": 23.6, "AR": 10.9}),
                ({"México": "20,7 %", "Argentina": 10}, {"MX": 20.7, "AR": 10.0}),
                ([{"pais": "Chile", "porcentaje": 6.5}, {"codigo": "CO", "pct": 6.4}, {"pais": "España", "porcentaje": 5}], {"CL": 6.5, "CO": 6.4}),
            ]
            for contenido, esperado in casos:
                open(r, "w").write(json.dumps(contenido))
                self.assertEqual(GP.pesos(r), esperado)
            open(r, "w").write("{no es json")
            self.assertEqual(GP.pesos(r), GP.PESOS_DEFECTO)
            open(r, "w").write(json.dumps({"ES": 90}))   # solo países fuera de la lista → defecto
            self.assertEqual(GP.pesos(r), GP.PESOS_DEFECTO)

    def test_plan_encadena_el_pais_previo_y_lee_guiones_existentes(self):
        w = dict(GP.PESOS_DEFECTO)
        plan = GP.plan(905, 6, pesos_=w)
        self.assertEqual([c for c, p in plan if p], [c for c in range(905, 911) if GP.toca_guino(c)])
        self.assertNotEqual(*[p for c, p in plan if c in (907, 908)])
        with mock.patch.object(GP, "_guiones_con_capitulo", return_value=[(906, "MX"), (850, "AR")]):
            self.assertEqual(GP.pais_previo(907), "MX")
            self.assertNotEqual(GP.plan(907, 1, pesos_=w)[0][1], "MX")   # el guiño anterior fue México: 907 rota

    @sin_entorno
    def test_guion_con_guino_correcto(self):
        g = F.guion_v9(CAP_MX, ("MX", "Ese garaje es de mi primo de Monterrey. Seguro."))
        self.assertEqual(GP.comprobar(g), [])
        with mock.patch.object(FSE, "PADRE_FRECUENCIA", 0):   # 13/12/2026: 907 toca padre; este test solo mira el guiño
            self.assertEqual(G._validar(g), [])

    @sin_entorno
    def test_guino_sin_campo_o_campo_sin_guino(self):
        g = F.guion_v9(CAP_MX); g["escenas"][1]["t"] = "Ese garaje es de mi primo de Monterrey. Seguro."
        self.assertTrue(any("sin el campo guino_pais" in x for x in GP.comprobar(g)))
        g = F.guion_v9(CAP_MX); g["guino_pais"] = "MX"
        self.assertTrue(any("no menciona" in x for x in GP.comprobar(g)))

    @sin_entorno
    def test_toca_y_no_lo_lleva_o_no_toca_y_lo_lleva(self):
        self.assertTrue(any("le toca un guiño de México" in x for x in GP.comprobar(F.guion_v9(CAP_MX))))
        g = F.guion_v9(CAP_SIN, ("MX", "Ese garaje es de mi primo de Monterrey. Seguro."))
        self.assertTrue(any("no lleva guiño" in x for x in GP.comprobar(g)))

    @sin_entorno
    def test_pais_distinto_al_que_toca_y_dos_paises(self):
        g = F.guion_v9(CAP_MX, ("AR", "Ese garaje es de mi prima de Rosario. Seguro."))
        self.assertTrue(any("Rosario" in x or "no menciona" in x or "le toca" in x for x in GP.comprobar(g)))
        g = F.guion_v9(CAP_MX, ("MX", "Ese garaje es de mi primo de Monterrey o de Bogotá. Seguro."))
        self.assertTrue(any("también" in x for x in GP.comprobar(g)))

    @sin_entorno
    def test_el_guino_no_ocupa_titulo_remate_cierre_ni_pregunta(self):
        for donde in ("titulo", "remate", "cierre", "pregunta"):
            g = F.guion_v9(CAP_MX, ("MX", "Ese garaje es de mi primo de Monterrey. Seguro."))
            if donde == "titulo":
                g["titulo_fijo"] = "CUANDO TE COBRAN LA LUZ EN MÉXICO"
            elif donde == "remate":
                g["escenas"][8]["t"] += " Un abrazo a los de México."
            elif donde == "cierre":
                g["escenas"][9]["t"] = "Un abrazo a los de México siempre."
            else:
                g["pregunta_final"]["texto"] = "¿Un congelador de México ahorra o descansa?"
            self.assertTrue(any("ocupa" in x for x in GP.comprobar(g)), donde)

    @sin_entorno
    def test_cero_estereotipos_ni_hechos_ni_acentos(self):
        malos = ["¡Órale, wey! Ese garaje es de mi primo de Monterrey.",
                 "En México todos tienen un garaje con congelador.",
                 "Los mexicanos siempre alquilan el garaje. Mi primo de Monterrey también.",
                 "Mi primo de Monterrey es un narco del congelador.",
                 "Ese garaje es de mi primo de Monterrey, che, boludo.",
                 "Esa suscripción era para bailar tango en Buenos Aires.",     # hallado en la prueba A/B del 11/12/2026: el tópico de postal también cuenta
                 "El garaje lo alquila mi primo de Monterrey, el del mariachi."]
        for t in malos:
            g = F.guion_v9(CAP_MX, ("MX", t))
            self.assertTrue(any("GUIÑO" in x for x in GP.comprobar(g)), t)

    @sin_entorno
    def test_el_pais_se_decide_por_codigo_no_por_el_modelo(self):
        # a 907 le toca México aunque el modelo escriba un guiño de Colombia coherente consigo mismo
        g = F.guion_v9(CAP_MX, ("CO", "Ese garaje es de mi prima de Medellín. Seguro."))
        self.assertTrue(any("le toca el guiño de México" in x for x in GP.comprobar(g)))

    @sin_entorno
    def test_el_campo_es_un_codigo_valido(self):
        g = F.guion_v9(CAP_MX, ("ZZ", "Ese garaje es de mi primo de Monterrey. Seguro."))
        self.assertTrue(any("no es un código" in x for x in GP.comprobar(g)))


class PersonasReales(unittest.TestCase):
    def test_nombres_y_rasgos_reconocibles_se_rechazan(self):
        for t in ("Eso lo dijo Milei en la tele.", "Ven con la banda presidencial, como en la mañanera.", "¡Pareces Messi regateando facturas!",
                  "Le gusta como a Shakira la cadera.", "Soy el chavo del ocho de la comunidad.", "Habla igual que Pedro Sánchez en el debate."):
            g = sustituir(F.guion_v9(), 1, t)
            self.assertTrue(GP.comprobar_personas_reales(g), t)
            self.assertTrue(any("PERSONA REAL" in x for x in GP.comprobar(g)), t)

    def test_palabras_corrientes_no_dan_falsos_rechazos(self):
        for t in ("Evita problemas, Rosa, que el presidente de la comunidad vive arriba.", "Mi franco es de domingo y el castillo de arena lo pagó la correa del coche.",
                  "La fox terrier del alcalde de mentira no existe."):
            g = sustituir(F.guion_v9(), 1, t)
            self.assertEqual(GP.comprobar_personas_reales(g), [], t)

    def test_el_guionista_la_aplica_a_todo_v9_y_la_autocritica_a_todo_borrador(self):
        g = sustituir(F.guion_v9(), 1, "Eso lo dijo Milei en la tele.")
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]):
            self.assertTrue(any("PERSONA REAL" in x for x in G._validar(g)))
        g.pop("_guion_v9")   # un borrador anterior aún sin voz ni render: la autocrítica también lo para
        self.assertTrue(any("PERSONA REAL" in x for x in AC._comprobaciones_v9(g)))

    @sin_entorno
    def test_sabias_que_sin_guino_y_sin_personas_reales(self):
        escenas = [{"e": "gancho", "h": "sindy", "t": "¿Sabías que unos chicles cambiaron las tiendas?"}, {"e": "gag", "h": "felipe", "t": "Los inventó mi primo."},
                   {"e": "remate", "h": "neo", "t": "Dato: hoy se escanean miles de millones de códigos. El de tu nómina, ninguno."}]
        ep = {"titulo_fijo": "EL PRIMER CÓDIGO DE BARRAS FUE UN CHICLE", "escenas": escenas, "guino_pais": "MX"}
        m = G._validar_hilo_sabias_que(ep, escenas)
        self.assertTrue(any("no lleva guiño de país" in x for x in m))
        ep.pop("guino_pais")
        self.assertEqual(G._validar_hilo_sabias_que(ep, escenas), [])
        escenas[2]["t"] = "Dato: como dijo Messi, los códigos mandan."
        self.assertTrue(any("PERSONA REAL" in x for x in G._validar_hilo_sabias_que(ep, escenas)))
        escenas[2]["t"] = "Dato: la factura sube sola."
        self.assertTrue(any("HILO" in x for x in G._validar_hilo_sabias_que(ep, escenas)))


class Prompt(unittest.TestCase):
    def test_el_prompt_v9_suma_y_el_anterior_queda_igual(self):
        nuevo, viejo = G._prompt(3, v9=True), G._prompt(3, v9=False)
        self.assertIn("R) GUIONES v9", nuevo)
        self.assertNotIn("R) GUIONES v9", viejo)
        self.assertNotIn("premisa_una_frase", viejo)
        for clave in ("premisa_una_frase", "CADA RÉPLICA RESPONDE O ESCALA", "TEST DEL HILO", "REGLA DE TRES", "DESPISTE", "CALLBACK", "NO EXPLICAR EL CHISTE",
                      "REMATE CORTO", "La multa de nadie", "La derrama", "PERSONAS REALES", "GUIÑO A LA AUDIENCIA LATINOAMERICANA", "guino_pais"):
            self.assertIn(clave, nuevo, clave)
        # todo lo que ya tenía el prompt anterior sigue estando en el nuevo (solo se añade)
        self.assertTrue(nuevo.startswith(viejo[:3000]))
        for frase in ("Dame algo, por mis hijos", "Qué pasa, loco", "Sin créditos de uso", "moraleja"):
            self.assertIn(frase, viejo); self.assertIn(frase, nuevo)

    def test_el_prompt_dice_a_que_capitulos_les_toca_guino(self):
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]), \
                mock.patch.object(G, "_siguiente_capitulo", return_value=905):
            p = G._prompt(4, v9=True)
        self.assertIn("capítulo 907: GUIÑO de México", p)
        self.assertIn("capítulo 905: SIN guiño", p)

    def test_retencion_semana_opcional(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "retencion_semana.md")
            with mock.patch.object(G, "RETENCION_SEMANA", ruta):
                self.assertEqual(G._retencion_semana(), "")
                self.assertIn("sin equipo/retencion_semana.md", G._bloque_v9(902, 3))
                open(ruta, "w", encoding="utf-8").write("\n".join(f"línea {i} de retención" for i in range(60)))
                t = G._retencion_semana()
                self.assertEqual(len(t.splitlines()), 25)
                b = G._bloque_v9(902, 3)
                self.assertIn("LECCIONES DE RETENCIÓN MEDIDAS", b)
                self.assertIn("línea 24 de retención", b)
                self.assertNotIn("línea 25 de retención", b)


def completo(g):
    """El borrador tal como llega a la autocrítica: con los campos que añade el Creador (V7) para no mezclar sus comprobaciones con las de v9."""
    g = copy.deepcopy(g)
    g["caso_real"] = {"caso_id": "prueba"}
    g.setdefault("avance_siguiente", "Mañana: quién paga el garaje.")
    g.setdefault("gancho_favorito", "¿Con quién te quedas: Rosa, Felipe o Sindy, para pagar la luz?")
    return g


class Autocritica(unittest.TestCase):
    def veredicto(self, **cambios):
        v = {"riesgo_rechazo": False, "motivos": [], "arreglo_sugerido": "", "premisa": "Rosa busca quién alquiló el garaje.",
             "golpes_con_mecanismo": [{"frase": f"f{i}", "mecanismo": "m"} for i in range(5)], "gancho_pregunta_abierta": True,
             "hilo_escenas": [{"escena": i, "avanza": True, "como": "escala"} for i in range(1, 10)], "giro_deriva_premisa": True,
             "remate_cierra_hilo": True, "salta_de_tema": False, "evoca_persona_real": False, "guino_problema": False}
        v.update(cambios)
        return v

    @sin_entorno
    def test_todo_bien_no_suspende(self):
        riesgo, motivos, extra = AC.evaluar(completo(F.guion_v9()), llamar=lambda p: self.veredicto())
        self.assertFalse(riesgo, motivos)
        self.assertEqual(extra["hilo"]["escenas_que_no_avanzan"], [])

    @sin_entorno
    def test_una_escena_que_no_avanza_suspende(self):
        h = [{"escena": i, "avanza": i not in (3, 5, 7), "como": "x"} for i in range(1, 10)]
        riesgo, motivos, extra = AC.evaluar(completo(F.guion_v9()), llamar=lambda p: self.veredicto(hilo_escenas=h))
        self.assertTrue(riesgo)
        self.assertTrue(any("la escena 3, 5, 7 no hace avanzar la premisa" in m for m in motivos), motivos)
        self.assertEqual(extra["hilo"]["escenas_que_no_avanzan"], [3, 5, 7])

    @sin_entorno
    def test_una_o_dos_escenas_flojas_son_aviso_no_suspenso(self):
        """Calibración de la prueba A/B del 11/12/2026: con el umbral en 1 el modelo suspendía casi todo, también el prompt anterior."""
        for flojas in ((5,), (5, 7)):
            h = [{"escena": i, "avanza": i not in flojas, "como": "x"} for i in range(1, 10)]
            riesgo, motivos, extra = AC.evaluar(completo(F.guion_v9()), llamar=lambda p: self.veredicto(hilo_escenas=h))
            self.assertFalse(riesgo, motivos)
            self.assertEqual(extra["hilo"]["escenas_que_no_avanzan"], list(flojas))

    @sin_entorno
    def test_giro_remate_y_saltos_suspenden(self):
        for campo, valor, frag in (("giro_deriva_premisa", False, "el giro no sale"), ("remate_cierra_hilo", False, "no cierra el hilo"),
                                   ("salta_de_tema", True, "salta de tema")):
            riesgo, motivos, _ = AC.evaluar(completo(F.guion_v9()), llamar=lambda p, c=campo, v=valor: self.veredicto(**{c: v}))
            self.assertTrue(riesgo, campo)
            self.assertTrue(any(frag in m for m in motivos), (campo, motivos))

    @sin_entorno
    def test_persona_real_y_guino_problematico(self):
        riesgo, motivos, _ = AC.evaluar(completo(F.guion_v9()), llamar=lambda p: self.veredicto(evoca_persona_real=True))
        self.assertTrue(riesgo and any("PERSONA REAL" in m for m in motivos))
        # el modelo marca guino_problema pero el guion no lleva guiño: se ignora
        riesgo, motivos, _ = AC.evaluar(completo(F.guion_v9()), llamar=lambda p: self.veredicto(guino_problema=True))
        self.assertFalse(riesgo, motivos)
        g = F.guion_v9(CAP_MX, ("MX", "Ese garaje es de mi primo de Monterrey. Seguro."))
        riesgo, motivos, _ = AC.evaluar(completo(g), llamar=lambda p: self.veredicto(guino_problema=True))
        self.assertTrue(riesgo and any("GUINO" in m for m in motivos))

    @sin_entorno
    def test_sin_los_campos_nuevos_manda_el_veredicto_de_siempre(self):
        v = {"riesgo_rechazo": False, "motivos": [], "arreglo_sugerido": ""}
        riesgo, motivos, extra = AC.evaluar(completo(F.guion_v9()), llamar=lambda p: v)
        self.assertFalse(riesgo)
        self.assertNotIn("hilo", extra)

    @sin_entorno
    def test_el_prompt_pide_el_test_del_hilo(self):
        p = AC._prompt_autocritica(F.guion_v9())
        for clave in ("TEST DEL HILO", "hilo_escenas", "giro_deriva_premisa", "remate_cierra_hilo", "salta_de_tema", "evoca_persona_real", "guino_problema"):
            self.assertIn(clave, p)
        # lo anterior sigue en el prompt
        for clave in ("CRITERIO RISA", "golpes_con_mecanismo", "gancho_pregunta_abierta", "CRITERIO NUEVO", "PRUEBA DE LA EXPLICACION"):
            self.assertIn(clave, p)

    @sin_entorno
    def test_mecanicas_v9_en_la_autocritica(self):
        g = sustituir(F.guion_v9(), 0, "Hola, hoy os cuento algo del garaje.")
        m = AC._comprobaciones_mecanicas(g)
        self.assertTrue(any("GANCHO v9" in x for x in m))
        g = F.guion_v9(); g.pop("premisa_una_frase")
        self.assertTrue(any("premisa_una_frase" in x for x in AC._comprobaciones_v9(g)))


if __name__ == "__main__":
    unittest.main()


class PadreCadaDos(unittest.TestCase):
    """13/12/2026: el padre de Rosa lo decide el código por capítulo (1 de cada 2), no el modelo."""
    def test_hoy_todos_llevan_padre(self):
        self.assertTrue(all(FSE.toca_padre(c) for c in range(900, 960)))

    def test_decide_el_codigo_y_es_estable(self):
      with mock.patch.object(FSE, "PADRE_FRECUENCIA", 2):
        v = [FSE.toca_padre(c) for c in range(900, 960)]
        self.assertEqual(v, [FSE.toca_padre(c) for c in range(900, 960)])
        self.assertTrue(20 <= sum(v) <= 40)
        self.assertIsNone(FSE.toca_padre(None)); self.assertIsNone(FSE.toca_padre("x")); self.assertIsNone(FSE.toca_padre(True))

    def test_capitulo_con_padre_sin_padre_se_rechaza_y_al_reves(self):
      with mock.patch.object(FSE, "PADRE_FRECUENCIA", 2):
        con = next(c for c in range(900, 960) if FSE.toca_padre(c)); sin = next(c for c in range(900, 960) if not FSE.toca_padre(c))
        esc_sin = [{"h": "rosa", "t": "Hola"}, {"h": "felipe", "t": "Eh"}]
        esc_con = esc_sin + [{"h": "padre", "e": "gag", "t": "Eso es un problema de mi corasón."}]
        self.assertTrue(any("le toca el padre" in x for x in FSE.comprobar_padre_capitulo({"capitulo": con}, esc_sin)))
        self.assertEqual(FSE.comprobar_padre_capitulo({"capitulo": con}, esc_con), [])
        self.assertTrue(any("no le toca el padre" in x for x in FSE.comprobar_padre_capitulo({"capitulo": sin}, esc_con)))
        self.assertEqual(FSE.comprobar_padre_capitulo({"capitulo": sin}, esc_sin), [])

    def test_apagado_con_frecuencia_cero(self):
        with mock.patch.object(FSE, "PADRE_FRECUENCIA", 0):
            self.assertEqual(FSE.comprobar_padre_capitulo({"capitulo": 900}, [{"h": "rosa", "t": "x"}]), [])

    def test_el_prompt_lista_los_capitulos(self):
        with mock.patch.object(GP, "AUDIENCIA", SIN_ARCHIVO), mock.patch.object(GP, "_guiones_con_capitulo", return_value=[]), \
                mock.patch.object(G, "_siguiente_capitulo", return_value=905):
            p = G._prompt(3)
        self.assertIn("R7. EL PADRE DE ROSA", p)
        self.assertIn("capítulo 905: CON EL PADRE", p)

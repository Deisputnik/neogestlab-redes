#!/usr/bin/env python3
"""Pruebas sin red del comparador fonético de réplicas (control_audio.verificar_replica, el mismo que usan voces_gemini.cortar y Calidad).
Casos reales del run 46301826422 (falsos negativos que deben pasar) y casos que DEBEN seguir rechazándose. NOTA: «vecino»/«vecina» y similares (1-2 letras) ya los toleraba _quitar_cercanas antes de esta pasada (aviso de Whisper); no se ha cambiado.
Uso: python3 herramientas/test_control_fonetico.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import control_audio as ca


def malo(guion, oido, jambo=False):
    f, s = ca.verificar_replica(guion, oido, es_jambo=jambo)
    return bool(f or s)


class FalsosNegativosReales(unittest.TestCase):
    def test_jacuzzi_yacuci(self):
        self.assertFalse(malo("¡Hostia, Rosa! Tu jacuzzi de plástico está rebosando al pasillo.", "Hostia, Rosa. Tu yacuci de plástico está rebosando al pasillo."))

    def test_derramas_de_ramas(self):
        self.assertFalse(malo("A mí no me salpiques. Yo no pago derramas tuberías.", "A mi no me salpiques, yo no pago de ramas, tu verías."))

    def test_jambo_loro_fijame(self):
        self.assertFalse(malo("Illo… al loro con la antena. Fíame dos pavos.", "Hilo, al oro con la antena, fíjame dos pa 'os.", jambo=True))

    def test_seseo_ceceo_y_grafias(self):
        self.assertFalse(malo("Qué cosa más rara, zapatillas de vaca.", "Que cosa mas rara, sapatillas de baca."))


class NegativosQueSigueRechazando(unittest.TestCase):
    def test_palabra_cambiada(self):
        self.assertTrue(malo("¡Hostia, Rosa! Tu jacuzzi de plástico está rebosando al pasillo.", "Hostia, Rosa. Tu pijama de plástico está rebosando al pasillo."))
        self.assertTrue(malo("Yo no pago derramas ni tuberías.", "Yo no pago hipotecas ni tuberías."))

    def test_palabra_omitida(self):
        self.assertTrue(malo("Tu jacuzzi de plástico está rebosando al pasillo.", "Tu jacuzzi de plástico rebosando al pasillo."))
        self.assertTrue(malo("Illo, al loro con la antena. Fíame dos pavos.", "Hilo, al loro con la antena. Fíame pavos.", jambo=True))

    def test_palabra_anadida(self):
        self.assertTrue(malo("Eso es condensación pura.", "Eso es condensación pura y dura."))
        self.assertTrue(malo("Tu jacuzzi está rebosando.", "Tu jacuzzi grande está rebosando."))

    def test_numeros_exactos(self):
        self.assertTrue(malo("Pagas veinte euros al mes.", "Pagas veintiuno euros al mes."))
        self.assertTrue(malo("Son 30 euros.", "Son 31 euros."))

    def test_balbuceo_real_jambo(self):
        self.assertTrue(malo("Illo, al loro con la antena.", "Hilo, alorgo la antena.", jambo=True))
        self.assertTrue(malo("Chacho, el menda entrena gratis. Dame un cigarro, quillo.", "Chacho, me da en trena gratis, dame un cigarriquillo.", jambo=True))

    def test_dos_letras_en_palabra_larga(self):
        self.assertTrue(malo("Tu jacuzzi de plástico.", "Tu yacusanti de plástico."))


class Coloquiales(unittest.TestCase):
    def test_pa_para_caso_real_541_7(self):
        self.assertFalse(malo("¡El Piezas saca el tubo pa calentar el patio! ¡Que lo resuelva Neo!", "El piezas saca el tubo para calentar el patio. Que lo resuelva Neo."))

    def test_contracciones_en_ambos_sentidos(self):
        self.assertFalse(malo("Es pa to el mundo.", "Es para todo el mundo."))
        self.assertFalse(malo("Voy pal súper.", "Voy para el súper."))
        self.assertFalse(malo("No hay ná de ná.", "No hay nada de nada."))
        self.assertFalse(malo("Tos los días lo mismo.", "Todos los días lo mismo."))
        self.assertFalse(malo("Pos vaya.", "Pues vaya."))
        self.assertFalse(malo("Entós me voy.", "Entonces me voy."))
        self.assertFalse(malo("Eso es para ti.", "Eso es pa ti."))

    def test_siguen_rechazadas(self):
        self.assertTrue(malo("Saca el tubo pa calentar el patio.", "Saca el tubo calentar el patio."))           # omitida
        self.assertTrue(malo("Saca el tubo pa calentar el patio.", "Saca el tubo por calentar el patio."))       # cambiada
        self.assertTrue(malo("Saca el tubo pa calentar el patio.", "Saca el tubo pero calentar el patio."))      # cambiada
        self.assertTrue(malo("Saca el tubo pa calentar el patio.", "Saca el tubo pa mañana calentar el patio.")) # añadida
        self.assertTrue(malo("Voy pal súper.", "Voy al súper."))                                                  # cambiada
        self.assertTrue(malo("No hay nada.", "No hay nadie."))                                                    # cambiada


class PromptJambo(unittest.TestCase):
    def test_articulacion_sin_mascullar(self):
        import json
        os.environ.setdefault("GEMINI_API_KEY", "x")
        import voces_gemini as vg
        for emo in (None, "normal", "seco", "cansado", "ironia", "chulea", "susurra", "grita"):
            st = vg.estilo("jambo", emo, "Dame un cigarro.")
            self.assertIn("articulate every word", st)
            for malo_ in ("half-voiced", "worn-out", "cracked", "murmur"):
                self.assertNotIn(malo_, st)
        self.assertEqual(vg.TEMPO_MAX["jambo"], 1.0)
        self.assertEqual(vg.CFG["voces"]["jambo"], "voice_jsbas0g97111")   # misma voz


class CuotaPendientes(unittest.TestCase):
    def test_agotada_no_relanza_y_con_cuota_si(self):
        import datetime as dt, json, shutil, tempfile, episodios_pendientes as ep
        d = tempfile.mkdtemp(); cwd = os.getcwd(); os.chdir(d)
        try:
            os.makedirs("cola/900_x"); json.dump({}, open("cola/900_x/eps.json", "w"))
            ahora = dt.datetime.now(dt.timezone.utc)
            json.dump({"_espera_voz": "gemini: faltan 2", "_espera_voz_desde": (ahora - dt.timedelta(hours=2)).isoformat()}, open("cola/900_x/post.json", "w"))
            self.assertEqual(ep.pendientes(neo_puede=lambda: True, cuota=lambda: False), [])
            self.assertEqual(ep.pendientes(neo_puede=lambda: True, cuota=lambda: True), ["900_x"])
        finally:
            os.chdir(cwd); shutil.rmtree(d, ignore_errors=True)

    def test_reinicio_es_medianoche_pacifico(self):
        import voces_para_cola as v
        r = v.reinicio_cuota()
        self.assertIn(r.hour, (7, 8)); self.assertEqual((r.minute, r.second), (0, 0))   # 08:00 UTC en invierno, 07:00 en verano


class ColetillaJambo(unittest.TestCase):
    """30/11/2026 (biblia v7): coletilla fija de Jambo «Dame algo, por mis hijos» y lo que Whisper puede oír."""
    def test_variantes_de_whisper_pasan(self):
        for oido in ("Hilo, dame argo por mi hijos.", "Illo, dame algo pormis hijos.", "Illo, dame algo po mis hijos.", "Illo, dame algo por mis ijos.", "Illo dame algo, por mi hijos"):
            self.assertFalse(malo("Illo… dame algo, por mis hijos.", oido, jambo=True), oido)
        self.assertFalse(malo("Chacho… ¿eso es gratis? Dame algo, por mis hijos.", "Chacho, ¿eso es gratis? Dame argo por mis hijos.", jambo=True))

    def test_sigue_rechazando_palabras_cambiadas_u_omitidas(self):
        self.assertTrue(malo("Illo… dame algo, por mis hijos.", "Illo, dame algo por mis nietos.", jambo=True))
        self.assertTrue(malo("Illo… dame algo, por mis hijos.", "Illo, dame algo por mis.", jambo=True))
        self.assertTrue(malo("Illo… dame algo, por mis hijos.", "Illo, dame mucho por mis hijos.", jambo=True))


if __name__ == "__main__":
    unittest.main(verbosity=2)

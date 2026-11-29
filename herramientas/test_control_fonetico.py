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


if __name__ == "__main__":
    unittest.main(verbosity=2)

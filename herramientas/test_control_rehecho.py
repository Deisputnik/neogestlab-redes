import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import calidad_api as CA


class ControlRehecho(unittest.TestCase):
    CTRL = {"aprobado": False, "bloqueos": ["voz distinta del guion: faltan ['rosa', 'eso'], sobran []"]}

    def test_rehecho_ignora_descuadre_de_voz(self):
        c = CA.control_audio_rehecho({"rehecho": {"formula": "expres_directo"}}, self.CTRL)
        self.assertTrue(c["aprobado"])
        self.assertEqual(c["bloqueos"], [])

    def test_rehecho_mantiene_otros_bloqueos(self):
        ctrl = {"aprobado": False, "bloqueos": self.CTRL["bloqueos"] + ["silencio de 1.2 s (máximo 0.6 s)"]}
        c = CA.control_audio_rehecho({"tipo": "recorte"}, ctrl)
        self.assertFalse(c["aprobado"])
        self.assertEqual(len(c["bloqueos"]), 1)

    def test_episodio_normal_no_cambia(self):
        self.assertIs(CA.control_audio_rehecho({"tipo": "jambo"}, self.CTRL), self.CTRL)


if __name__ == "__main__":
    unittest.main()

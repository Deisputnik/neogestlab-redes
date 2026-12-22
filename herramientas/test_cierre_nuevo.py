import os
import tempfile
import unittest

from cierre_nuevo import CLIP, necesita_cierre


class NecesitaCierre(unittest.TestCase):
    def test_solo_episodios_largos_y_rehecho_completo(self):
        with tempfile.TemporaryDirectory() as d:
            serie = {"formato": "Serie El Jambo — ¿Sabías que?", "tipo": "reel", "motor": "estudio-actions",
                     "_video_externo_usado": "https://…/render/x.mp4"}   # así llegan de verdad las piezas de la cola
            self.assertFalse(necesita_cierre(serie, d))                       # sin eps.json
            open(os.path.join(d, "eps.json"), "w").close()
            self.assertTrue(necesita_cierre(serie, d))
            self.assertFalse(necesita_cierre(dict(serie, _cierre_corregido="x"), d))
            self.assertFalse(necesita_cierre(dict(serie, motor="sketch"), d))
            self.assertFalse(necesita_cierre({"formato": "Promo de marca"}, d))
            self.assertTrue(necesita_cierre({"rehecho": {"formula": "golpe_primero"}}, d))
            self.assertFalse(necesita_cierre({"rehecho": {"formula": "expres_directo"}}, d))

    def test_clip_presente(self):
        self.assertTrue(os.path.getsize(CLIP) > 100_000)


if __name__ == "__main__":
    unittest.main()

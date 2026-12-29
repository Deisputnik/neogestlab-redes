import datetime as dt
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import salud_diaria as S

AHORA = dt.datetime(2026, 12, 29, 12, tzinfo=dt.timezone.utc)


class Salud(unittest.TestCase):
    def test_causa_del_registro_sin_datos_sensibles(self):
        log = "j\ts\t2026-12-29T01:00:00.1Z ##[error]FALLO con persona@ejemplo.es en https://x.y/z?token=abc\nj\ts\t2026-12-29T01:00:01Z ##[error]Process completed with exit code 1."
        self.assertEqual(S.causa(log), "FALLO con (correo) en https://x.y/z")
        self.assertEqual(S.causa("j\ts\t2026-12-29T01:00:00Z No se pudo instalar ffmpeg"), "No se pudo instalar ffmpeg")

    def test_datos_parados_mas_de_48_horas(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(S, "RAIZ", d), mock.patch.object(S, "REMOTOS", {}), \
                mock.patch.object(S, "DATOS", {"a.json": r'"g": "([^"]+)"', "b.json": r'"g": "([^"]+)"'}):
            for nombre, f in (("a.json", "2026-12-19"), ("b.json", "2026-12-29T08:00:00Z")):
                with open(os.path.join(d, nombre), "w") as h:
                    h.write('{"g": "%s"}' % f)
            self.assertEqual(S.parados(AHORA), ["`a.json`: parado desde el 19/12 (9 días)"])

    def test_sin_fallos_y_treinta_dias(self):
        entrada, rojos = S.redactar("29/12/2026", {"o/r": []}, [], [], [], "nada")
        self.assertEqual(rojos, 0)
        self.assertIn("- sin fallos", entrada)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(S, "SALIDA", os.path.join(d, "s.md")):
            for i in range(35):
                S.anotar(f"día{i:02d}\n- sin fallos")
            S.anotar("día34\n- repetido")
            with open(S.SALIDA) as f:
                s = f.read()
        self.assertEqual(s.count("\n## "), 30)
        self.assertIn("repetido", s)


if __name__ == "__main__":
    unittest.main()

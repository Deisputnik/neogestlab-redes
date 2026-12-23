#!/usr/bin/env python3
"""El máster del ciclo mide el resultado y repite con más margen si el pico se pasa (676, 23/12/2026)."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import publicar_gh as P  # noqa: E402


class Master(unittest.TestCase):
    def _con(self, medidas):
        d = tempfile.mkdtemp()
        v = os.path.join(d, "v.mp4")
        open(v, "w").close()
        ordenes = []

        def ffmpeg(cmd, **k):
            ordenes.append(cmd)
            open(cmd[-1], "w").close()
        with mock.patch.object(P, "_lufs_pico", side_effect=medidas), mock.patch.object(P.subprocess, "run", side_effect=ffmpeg):
            return P.masterizar_externo(v), len(ordenes)

    def test_correcto_no_se_toca(self):
        self.assertEqual(self._con([(-14.1, -1.6)]), ((-14.1, -1.6, None), 0))

    def test_pico_alto_tras_el_master_se_repite(self):
        self.assertEqual(self._con([(-14.7, -1.3), (-14.3, -0.76), (-14.4, -1.7)]), ((-14.7, -1.3, (-14.4, -1.7)), 2))

    def test_si_nada_cumple_se_queda_el_mejor(self):
        r, n = self._con([(-20.0, -6.0), (-15.2, -2.0), (-14.7, -1.2), (-15.5, -2.0), (-15.5, -2.0), (-15.5, -2.0)])
        self.assertEqual((r[2], n), ((-14.7, -1.2), 5))


if __name__ == "__main__":
    unittest.main()

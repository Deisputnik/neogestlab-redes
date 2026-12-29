import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guardia_youtube as G


class TopeDiario(unittest.TestCase):
    def test_no_pasa_del_tope_del_dia_aunque_se_lance_varias_veces(self):
        videos = [{"id": f"v{i}", "status": {"privacyStatus": "public"}} for i in range(100)]
        resp = (200, {}, json.dumps({"status": {"containsSyntheticMedia": True}}).encode())
        with tempfile.TemporaryDirectory() as d, mock.patch.object(G, "RAIZ", d), mock.patch.object(G, "_log"), \
                mock.patch.object(G.youtube, "_peticion", return_value=resp):
            os.makedirs(os.path.join(d, "equipo", "control"))
            hechos = [G.etiquetar_ia("t", videos, maximo=40) for _ in range(3)]
        self.assertEqual(hechos, [40, G.TOPE_IA_DIA - 40, 0])


if __name__ == "__main__":
    unittest.main()

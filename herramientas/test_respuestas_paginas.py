import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with mock.patch.dict(os.environ, {"PAGE_TOKEN": "falso"}), mock.patch("token_pagina.token_de_pagina", return_value="falso"):
    import respuestas_chat as R

MUCHO = (400, {"error": {"code": 1, "message": "Please reduce the amount of data you're asking for, then retry your request"}})


class Paginas(unittest.TestCase):
    def meta(self, maximo, hay=40):
        def llamar(ruta, params=None):
            if params["limit"] > maximo:
                return MUCHO
            i = int(params.get("after") or 0)
            f = min(i + params["limit"], hay)
            return 200, {"data": list(range(i, f)), "paging": {"cursors": {"after": str(f)}, "next": "x" if f < hay else None}}
        return llamar

    def test_pide_menos_y_completa_las_25_sin_repetir(self):
        st, r = R.leer_conversaciones(self.meta(3))
        self.assertEqual((st, r["data"]), (200, list(range(25))))

    def test_si_ni_de_una_en_una_devuelve_el_error(self):
        self.assertEqual(R.leer_conversaciones(self.meta(0)), MUCHO)

    def test_otro_error_no_se_reintenta(self):
        self.assertEqual(R.leer_conversaciones(lambda ruta, params=None: (400, {"error": {"code": 190}}))[0], 400)


if __name__ == "__main__":
    unittest.main()

import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sin_vistas as S

AHORA = dt.datetime(2026, 12, 29, tzinfo=dt.timezone.utc)


def post(slug, vistas, dias=10, red="tiktok", **x):
    return {"marca": "neogest", "red": red, "pieza": slug, "vistas": vistas, "publicado": (AHORA - dt.timedelta(days=dias)).isoformat(), **x}


class SinVistas(unittest.TestCase):
    def test_solo_episodios_de_tiktok_a_cero_y_con_tres_dias(self):
        posts = [post("500_jambo_a", 0), post("501_jambo_b", 0, dias=1), post("502_jambo_c", 9), post("503_jambo_d", 0, red="instagram"),
                 post("rec1_jambo", 0), post("504_jambo_e", 0, excluido=True), post("505_jambo_f", None), post("506_jambo_g", 0), post("506_jambo_g", 40)]
        self.assertEqual([x["slug"] for x in S.piezas(posts, AHORA)], ["500_jambo_a"])


if __name__ == "__main__":
    unittest.main()

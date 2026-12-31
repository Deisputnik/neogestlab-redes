"""Marca «retenida» (31/12/2026): el montaje monta la pieza sin darle hueco y ni el publicador ni el relevo la sacan."""
import datetime as dt, json, os, sys, tempfile, unittest
from unittest import mock

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
sys.path.insert(0, os.path.dirname(H))
import montar_episodio as M
import publicar_gh as P
import relevo as R
from test_bucle45 import GUION


class Retenida(unittest.TestCase):
    def montar(self, extra):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "g.json")
            with open(f, "w", encoding="utf-8") as fh:
                json.dump({**GUION, "capitulo": 999, "slug": "prueba_retenida_zz", "titulo_fijo": "CUANDO SE PRUEBA LA RETENIDA ZZ", **extra}, fh)
            escrito = {}
            with mock.patch.object(M, "COLA", os.path.join(d, "cola")), mock.patch.object(M, "PROCESADOS", os.path.join(d, "p")), \
                 mock.patch.object(M, "DESCARTADOS", os.path.join(d, "x")), mock.patch.object(M.CO, "aprobado", return_value=True), \
                 mock.patch.object(M.BU, "puerta", return_value=("ok", "")), mock.patch.object(M, "pre_entrega", return_value=([], [])), \
                 mock.patch.object(M, "escribir", side_effect=lambda r, x: escrito.__setitem__(os.path.basename(r), x)), \
                 mock.patch.object(M, "mover"):
                M.main([f, "--sin-voz", "--ahora", "2027-01-02T10:00:00Z"])
            return escrito.get("post.json")

    def test_el_montaje_respeta_la_marca(self):
        normal, retenida = self.montar({}), self.montar({"_retenida": "el dueño la ve antes"})
        self.assertNotIn("_retenida", normal)
        self.assertEqual(retenida["_retenida"], "el dueño la ve antes")
        self.assertGreater(dt.datetime.fromisoformat(retenida["cuando"]), dt.datetime.fromisoformat("2027-03-01T00:00:00+00:00"))

    def test_ni_se_publica_ni_se_adelanta(self):
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, "cola", "999_x")
            os.makedirs(c)
            for n, x in (("post.json", {"_retenida": "sí", "cuando": "2027-01-02T10:00:00+01:00"}), ("calidad.json", {"aprobado": True, "nota": 99})):
                with open(os.path.join(c, n), "w", encoding="utf-8") as fh:
                    json.dump(x, fh)
            self.assertFalse(P.puede_publicar(c))
            with mock.patch.object(R, "RAIZ", d):
                self.assertEqual(R.cola_reels(), [])


if __name__ == "__main__":
    unittest.main()

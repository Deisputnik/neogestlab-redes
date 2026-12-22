"""22/12/2026: una pieza con re-render pedido no puede quedarse bloqueada (ni renderizable ni publicable)."""
import json, os, sys, tempfile, unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import episodios_pendientes as EP
import publicar_gh as P


class LiberarRerender(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        antes = os.getcwd(); os.chdir(self.t.name); self.addCleanup(os.chdir, antes)
        os.mkdir("cola")

    def pieza(self, n, eps=True, **post):
        os.mkdir(f"cola/{n}")
        json.dump({"cuando": "2026-12-22T11:30:00+01:00", **post}, open(f"cola/{n}/post.json", "w"))
        json.dump({"aprobado": True, "nota": 94}, open(f"cola/{n}/calidad.json", "w"))
        if eps:
            json.dump({}, open(f"cola/{n}/eps.json", "w"))

    def leer(self, n, f="post"):
        return json.load(open(f"cola/{n}/{f}.json"))

    def test_solo_libera_el_rerender_pedido(self):
        self.pieza("a", renderizado=False, _video_externo_usado="x", asset="a.mp4")
        self.pieza("b", renderizado="2026-12-21T09:00:00+00:00", _video_externo_usado="x", asset="b.mp4")
        self.pieza("c", eps=False, renderizado=False, _video_externo_usado="x", asset="c.mp4")
        self.pieza("d", renderizado=False, video_externo="nuevo", _video_externo_usado="x")
        self.assertEqual(EP.pendientes(), [])
        with mock.patch.object(P, "COLA", "cola"), mock.patch.object(P, "log"):
            self.assertEqual(P.liberar_rerender(), ["a"])
            self.assertEqual(P.liberar_rerender(), [])
        self.assertEqual(EP.pendientes(), ["a"])
        self.assertNotIn("asset", self.leer("a"))
        self.assertFalse(self.leer("a", "calidad")["aprobado"])
        for n in "bcd":
            self.assertEqual(self.leer(n)["_video_externo_usado"], "x")
            self.assertTrue(self.leer(n, "calidad")["aprobado"])


if __name__ == "__main__":
    unittest.main()

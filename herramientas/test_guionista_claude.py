import io, json, os, sys, unittest, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guionista_claude as C
import guionista_gemini as G


class GuionistaClaude(unittest.TestCase):
    def test_el_ejemplo_pasa_el_validador(self):
        ep = json.load(open(os.path.join(C.DIR, "ejemplo.json"), encoding="utf-8"))
        ep["_guion_v9"] = ep["_guion_v10"] = True
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(G._validar(ep), [])

    def test_el_encargo_es_corto(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            C.preparar(2)
        txt = buf.getvalue()
        if txt.startswith("NO HACE FALTA"):
            return
        self.assertLess(len(txt), 30000)
        self.assertIn("PROTAGONISTA", txt)


if __name__ == "__main__":
    unittest.main()

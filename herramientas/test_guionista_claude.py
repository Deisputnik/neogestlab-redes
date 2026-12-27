from unittest import mock
import io, json, os, sys, unittest, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guionista_claude as C
import guionista_gemini as G


class GuionistaClaude(unittest.TestCase):
    def test_el_ejemplo_pasa_el_validador(self):
        ep = json.load(open(os.path.join(C.DIR, "ejemplo.json"), encoding="utf-8"))
        ep["_guion_v9"] = ep["_guion_v10"] = True
        with contextlib.redirect_stdout(io.StringIO()):
            motivos = G._validar(ep)
        # 19/12/2026: el ejemplo es de forma; su número de capítulo y su guiño dependen de lo ya guardado en el repo
        motivos = [m for m in motivos if "ya está usado" not in m and "le toca el guiño" not in m]
        self.assertEqual(motivos, [])

    def test_el_encargo_es_corto(self):
        buf = io.StringIO()
        with mock.patch.object(C, "_parte2_pendiente", return_value=None), contextlib.redirect_stdout(buf):
            C.preparar(2)
        txt = buf.getvalue()
        if txt.startswith("NO HACE FALTA"):
            return
        self.assertLess(len(txt), 30800)   # 25/12/2026: +trato del Nene y juego con el padre (antes 30000; peor caso medido ~30300)
        self.assertIn("PROTAGONISTA", txt)


if __name__ == "__main__":
    unittest.main()

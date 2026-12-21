"""Content ID (02/12, 09/12 y 21/12/2026): toda la biblioteca comedia de Pixabay está prohibida; solo Kevin MacLeod con crédito."""
import pathlib, re, unittest

SRC = (pathlib.Path(__file__).parent / "estudio" / "gen_episodios.py").read_text(encoding="utf-8")


def _cargar():
    ini = SRC.index("MUSICA = {")
    fin = SRC.index("def promo_empresa")
    ns = {}
    exec(SRC[ini:fin], ns)
    return ns


class PistasProhibidas(unittest.TestCase):
    def test_rotacion_sin_prohibidas(self):
        ns = _cargar()
        for n in range(1, 2000):
            self.assertNotIn(ns["musica_de"](str(n))["track"], ns["PISTAS_PROHIBIDAS"])

    def test_episodio_no_puede_pedirla(self):
        ns = _cargar()
        for n in ("546", "550", "554"):
            for t in ("comedia:4", "comedia:2", "comedia:3", "comedia:1"):
                m = ns["musica_final"](n, {"musica": {"track": t}})
                self.assertNotIn(m["track"], ns["PISTAS_PROHIBIDAS"])

    def test_consecutivos_distintos(self):
        ns = _cargar()
        pistas = [ns["musica_final"](str(n), {})["track"] for n in range(540, 600)]
        self.assertTrue(all(a != b for a, b in zip(pistas, pistas[1:])))

    def test_solo_kevin_macleod_y_existe_el_archivo(self):
        ns = _cargar()
        raiz = pathlib.Path(__file__).parent.parent
        for n in range(500, 520):
            m = ns["musica_final"](str(n), {})
            self.assertTrue(m["track"].startswith("kmacleod:"))
            self.assertTrue((raiz / "render" / "estudio" / "public" / m["url"].lstrip("/")).exists(), m["url"])

    def test_credito_coincide_con_el_montaje(self):
        import sys
        sys.path.insert(0, str(pathlib.Path(__file__).parent))
        import montar_episodio as M
        ns = _cargar()
        for n in range(600, 640):
            self.assertEqual(ns["titulo_musica"](n), M.titulo_musica(n))
            self.assertIn("Kevin MacLeod", M.musica_txt(n))

    def test_directiva_la_recoge(self):
        d = (pathlib.Path(__file__).parent.parent / "equipo" / "DIRECTIVA_VIGENTE.md").read_text(encoding="utf-8")
        self.assertIn("comedia:4", d)
        self.assertIn("comedia:2", d)


if __name__ == "__main__":
    unittest.main()

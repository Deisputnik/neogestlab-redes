"""22/12/2026: con el permiso de Meta anulado no se pierde ninguna pieza y YouTube sigue saliendo, una sola vez."""
import datetime as dt, json, os, sys, tempfile, unittest
from unittest import mock

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import publicar_gh as P

CAIDO = "Error validating access token: The session has been invalidated (código 190, subcódigo 460)"


class PermisoMeta(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.cola, self.pub, self.err = (os.path.join(self.t.name, x) for x in ("cola", "publicados", "errores"))
        for d in (self.cola, self.pub, self.err):
            os.mkdir(d)
        self.yt = mock.Mock(side_effect=lambda v, p, n: {"estado": "publicado", "enlace": n})
        self.ig = mock.Mock(side_effect=P.ErrorAPI(CAIDO))
        def gh(*a, **k):
            if a[:2] == ("release", "download"):
                open(os.path.join(a[a.index("-D") + 1], a[a.index("-p") + 1]), "w").close()
        for n, v in dict(COLA=self.cola, PUBLICADOS=self.pub, ERRORES=self.err, log=mock.Mock(), gh=gh, puede_publicar=lambda c: True,
                         publicar_en_youtube=self.yt, publicar_reel=self.ig, publicar_en_facebook=mock.Mock(return_value={"estado": "publicado"}),
                         historia_de_publicacion=mock.Mock(return_value={}), capitulos_primero=lambda x: x).items():
            p = mock.patch.object(P, n, v); p.start(); self.addCleanup(p.stop)

    def pieza(self, n, horas=1, base=None, **post):
        d = os.path.join(base or self.cola, n); os.mkdir(d)
        cuando = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=horas)).isoformat()
        json.dump({"tipo": "reel", "cuando": cuando, "renderizado": "x", "asset": n + ".mp4", **post}, open(d + "/post.json", "w"))
        return d

    def leer(self, d):
        return json.load(open(d + "/post.json"))

    def test_no_gasta_intentos_y_youtube_sale_una_vez(self):
        a, b = self.pieza("a", 3), self.pieza("b", 2)
        P.publicar_pendientes({})
        self.assertEqual(self.yt.call_count, 1)
        P.publicar_pendientes({}); P.publicar_pendientes({}); P.publicar_pendientes({})
        self.assertEqual(sorted(c.args[2] for c in self.yt.call_args_list), ["a", "b"])
        for d in (a, b):
            self.assertNotIn("_intentos", self.leer(d))
        self.assertEqual(os.listdir(self.err), [])

    def test_al_volver_el_permiso_publica_sin_repetir_youtube(self):
        self.pieza("a", 50, _espera_token=True, _youtube_hecho={"estado": "publicado", "enlace": "viejo"})
        self.ig.side_effect = None; self.ig.return_value = {"media_id": "1"}
        P.publicar_pendientes({})
        self.yt.assert_not_called()
        self.assertEqual(json.load(open(self.pub + "/a/resultado.json"))["youtube"]["enlace"], "viejo")

    def test_otro_error_sigue_gastando_intentos(self):
        d = self.pieza("a"); self.ig.side_effect = P.ErrorAPI("vídeo no válido (código 352)")
        P.publicar_pendientes({})
        self.assertEqual(self.leer(d)["_intentos"], 1)

    def test_recupera_solo_lo_que_cayo_por_el_permiso(self):
        for n, e, h in (("a", CAIDO, 5), ("b", "Caducado", 5), ("c", CAIDO, 200)):
            d = self.pieza(n, h, self.err, _intentos=3)
            json.dump({"error": e}, open(d + "/resultado.json", "w"))
        self.assertEqual(P.recuperar_por_token(), ["a"])
        self.assertNotIn("_intentos", self.leer(self.cola + "/a"))
        self.assertEqual(sorted(os.listdir(self.err)), ["b", "c"])


if __name__ == "__main__":
    unittest.main()

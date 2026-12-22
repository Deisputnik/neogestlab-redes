#!/usr/bin/env python3
"""Norma del dueño (22/12/2026): toda publicación nueva sale en la historia y un fallo de la historia no rompe nada."""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import facebook  # noqa: E402
import publicar_gh  # noqa: E402


class Historias(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile(suffix=".mp4", delete=False)
        f.write(b"x")
        f.close()
        self.video = f.name
        self.addCleanup(os.remove, f.name)
        for n in ("_token", "_peticion", "comentar_primero"):
            p = mock.patch.object(facebook, n, return_value="t")
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.object(publicar_gh, "log")
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch.object(facebook, "credenciales_listas", return_value=True)
        p.start()
        self.addCleanup(p.stop)

    def _duracion(self, d):
        return mock.patch.object(facebook.subprocess, "run", return_value=mock.Mock(stdout=f"{d}\n"))

    def test_reel_de_facebook_va_a_la_historia(self):
        rutas = []

        def falso(ruta, metodo="GET", **p):
            rutas.append((ruta.split("/")[-1], p.get("upload_phase")))
            return {"video_id": "1", "upload_url": "u", "post_id": "9"}
        with self._duracion(30), mock.patch.object(facebook, "graph", side_effect=falso):
            r = facebook.publicar_reel(self.video, {"texto": "a"})
        self.assertEqual(r["historia"], {"estado": "publicada", "id": "9"})
        self.assertIn(("video_stories", "finish"), rutas)

    def test_fallo_de_historia_no_rompe_el_reel(self):
        def falso(ruta, metodo="GET", **p):
            if "stories" in ruta:
                raise RuntimeError("HTTP 400")
            return {"video_id": "1", "upload_url": "u"}
        with self._duracion(30), mock.patch.object(facebook, "graph", side_effect=falso):
            r = facebook.publicar_reel(self.video, {"texto": "a"})
        self.assertEqual((r["estado"], r["historia"]["estado"]), ("publicado", "error"))

    def test_recorta_si_no_cabe(self):
        with self._duracion(70) as run:
            self.assertTrue(facebook.video_para_historia(self.video).endswith("_historia.mp4"))
            self.assertEqual(run.call_count, 2)
        with self._duracion(45):
            self.assertEqual(facebook.video_para_historia(self.video), self.video)

    def test_instagram(self):
        cfg = {"ig_user_id": "7"}
        with self._duracion(30), mock.patch.object(publicar_gh, "_subir_directo", return_value="c") as sub, \
                mock.patch.object(publicar_gh, "api", return_value={"id": "m"}):
            self.assertEqual(publicar_gh.historia_de_publicacion(cfg, video=self.video)["media_id"], "m")
        self.assertEqual(sub.call_args[0][1]["media_type"], "STORIES")
        with self._duracion(30), mock.patch.object(publicar_gh, "_subir_directo", side_effect=RuntimeError("no")):
            self.assertEqual(publicar_gh.historia_de_publicacion(cfg, video=self.video)["estado"], "error")

    def test_instagram_por_url_si_falla_la_subida_directa(self):
        with self._duracion(30), mock.patch.object(publicar_gh, "_subir_directo", side_effect=publicar_gh.ErrorAPI("ProcessingFailedError")), \
                mock.patch.object(publicar_gh, "gh") as gh, mock.patch.object(publicar_gh, "crear_contenedor_url", return_value="c") as url, \
                mock.patch.object(publicar_gh, "api", return_value={"id": "m"}):
            self.assertEqual(publicar_gh.historia_de_publicacion({"ig_user_id": "7"}, video=self.video)["estado"], "publicada")
        self.assertEqual(url.call_args[0][1], {"media_type": "STORIES"})
        self.assertEqual([c[0][1] for c in gh.call_args_list], ["upload", "delete-asset"])
        os.remove(os.path.splitext(self.video)[0] + "_hist_url.mp4")

    def test_con_cierre_corregido_no_se_usa_la_url_original(self):
        p = {"_video_externo_usado": "https://x/a.mp4"}
        self.assertEqual(publicar_gh._externo_publico(p), "https://x/a.mp4")
        self.assertIsNone(publicar_gh._externo_publico(dict(p, _cierre_corregido="hoy")))

    def test_reintento_de_historia(self):
        import datetime as dt
        import json
        with tempfile.TemporaryDirectory() as d:
            c = os.path.join(d, "671_x")
            os.makedirs(c)
            ahora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            json.dump({"publicado": ahora, "historia": {"estado": "error"}}, open(c + "/resultado.json", "w"))
            json.dump({"asset": "a.mp4", "_video_externo_usado": "https://x/a.mp4"}, open(c + "/post.json", "w"))
            with mock.patch.object(publicar_gh, "PUBLICADOS", d), mock.patch.object(publicar_gh, "gh"), \
                    mock.patch.object(publicar_gh.urllib.request, "urlretrieve"), mock.patch.object(publicar_gh, "necesita_cierre", return_value=False), \
                    mock.patch.object(publicar_gh, "historia_de_publicacion", side_effect=lambda *a, **k: {"estado": "publicada"}) as h:
                publicar_gh.reintentar_historias({})
                publicar_gh.reintentar_historias({})
            self.assertEqual(h.call_count, 1)
            self.assertEqual(json.load(open(c + "/resultado.json"))["historia"], {"estado": "publicada", "intentos": 2})


if __name__ == "__main__":
    unittest.main()

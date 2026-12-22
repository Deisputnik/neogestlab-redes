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


if __name__ == "__main__":
    unittest.main()

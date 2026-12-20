import datetime as dt, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prioridad_padre as P

UTC = dt.timezone.utc
AHORA = dt.datetime(2026, 12, 13, 10, 0, tzinfo=UTC)


def mk(raiz, nombre, cuando, padre=False, nota=92, video=True, extra=None):
    d = os.path.join(raiz, "cola", nombre); os.makedirs(d)
    post = {"tipo": "reel", "cuando": cuando, "renderizado": video}
    post.update(extra or {})
    json.dump(post, open(os.path.join(d, "post.json"), "w"))
    json.dump({"aprobado": True, "nota": nota}, open(os.path.join(d, "calidad.json"), "w"))
    esc = [{"h": "rosa", "t": "x"}] + ([{"h": "padre", "t": "y"}] if padre else [])
    json.dump([{"escenas": esc}], open(os.path.join(d, "eps.json"), "w"))


class Prioridad(unittest.TestCase):
    def test_el_nuevo_con_padre_pasa_delante_y_los_huecos_se_conservan(self):
        with tempfile.TemporaryDirectory() as r:
            mk(r, "610_jambo_a", "2026-12-14T16:30:00+01:00")
            mk(r, "611_jambo_b", "2026-12-14T19:40:00+01:00")
            mk(r, "620_jambo_c", "2026-12-18T16:30:00+01:00", padre=True)
            c = P.planificar(AHORA, r)
            nuevos = {os.path.basename(k): v for k, v, _ in c}
            self.assertEqual(nuevos["620_jambo_c"], dt.datetime(2026, 12, 14, 15, 30, tzinfo=UTC))
            self.assertEqual(sorted(v for v in nuevos.values()), sorted(nuevos.values()))
            P.aplicar(c)
            fechas = sorted(json.load(open(os.path.join(r, "cola", n, "post.json")))["cuando"] for n in os.listdir(os.path.join(r, "cola")))
            self.assertEqual(fechas, ["2026-12-14T16:30:00+01:00", "2026-12-14T19:40:00+01:00", "2026-12-18T16:30:00+01:00"])
            self.assertEqual(json.load(open(os.path.join(r, "cola", "620_jambo_c", "post.json")))["cuando"], "2026-12-14T16:30:00+01:00")

    def test_sin_vídeo_o_sin_nota_no_mueve_nada(self):
        with tempfile.TemporaryDirectory() as r:
            mk(r, "610_jambo_a", "2026-12-14T16:30:00+01:00")
            mk(r, "620_jambo_c", "2026-12-18T16:30:00+01:00", padre=True, video=False)
            self.assertEqual(P.planificar(AHORA, r), [])
        with tempfile.TemporaryDirectory() as r:
            mk(r, "610_jambo_a", "2026-12-14T16:30:00+01:00")
            mk(r, "620_jambo_c", "2026-12-18T16:30:00+01:00", padre=True, nota=80)
            self.assertEqual(P.planificar(AHORA, r), [])

    def test_no_toca_huecos_cercanos_rehechos_ni_promos(self):
        with tempfile.TemporaryDirectory() as r:
            mk(r, "609_jambo_a", "2026-12-13T11:30:00+01:00")           # a < 3 h
            mk(r, "rec1_gp_x", "2026-12-14T10:00:00+01:00")            # no es jambo
            mk(r, "807_promo", "2026-12-14T13:40:00+01:00")
            mk(r, "620_jambo_c", "2026-12-18T16:30:00+01:00", padre=True)
            self.assertEqual(P.planificar(AHORA, r), [])

    def test_si_ya_va_primero_no_cambia_nada(self):
        with tempfile.TemporaryDirectory() as r:
            mk(r, "620_jambo_c", "2026-12-14T16:30:00+01:00", padre=True)
            mk(r, "610_jambo_a", "2026-12-18T16:30:00+01:00")
            self.assertEqual(P.planificar(AHORA, r), [])


if __name__ == "__main__":
    unittest.main()


class RelevoPrefiereNuevos(unittest.TestCase):
    def test_con_padre_detecta_nuevo(self):
        import relevo
        with tempfile.TemporaryDirectory() as r:
            mk(r, "620_jambo_c", "2026-12-18T16:30:00+01:00", padre=True)
            mk(r, "610_jambo_a", "2026-12-14T16:30:00+01:00")
            self.assertTrue(relevo.con_padre(os.path.join(r, "cola", "620_jambo_c")))
            self.assertFalse(relevo.con_padre(os.path.join(r, "cola", "610_jambo_a")))

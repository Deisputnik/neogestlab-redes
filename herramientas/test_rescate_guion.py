#!/usr/bin/env python3
"""Pruebas del rescate de guion (10/12/2026). Sin red ni API: cliente falso."""
import glob, json, os, sys, tempfile, types, unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import rescate_guion as RG
import rescate_guion_api as RA

EJ = sorted(glob.glob(os.path.join(os.path.dirname(AQUI), "equipo", "guiones_gemini", "ejemplos_v7", "*.json")))[0]


def pieza(tmp, slug="900_jambo_prueba", calidad=True):
    d = os.path.join(tmp, slug)
    os.makedirs(d)
    g = json.load(open(EJ, encoding="utf-8"))
    for e in g["escenas"]:
        e.setdefault("v", e.get("t"))
    json.dump(g, open(f"{d}/guion.json", "w", encoding="utf-8"))
    json.dump([{"slug": slug, "escenas": g["escenas"]}], open(f"{d}/eps.json", "w", encoding="utf-8"))
    json.dump({"renderizado": "2026-12-09T01:00:00+00:00", "_video_externo_usado": "x", "asset": "a.mp4", "cuando": "2026-12-11T10:00:00+01:00"}, open(f"{d}/post.json", "w"))
    if calidad:
        json.dump({"aprobado": False, "nota": 80, "motivos": ["Gancho del segundo cero no cumple (R1)"], "como_arreglarlo": "reescribir el gancho"}, open(f"{d}/calidad.json", "w"))
    json.dump({"aprobado": False}, open(f"{d}/control_audio.json", "w"))
    return d, g


class Rescate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self._cola, RG.COLA, RA.COLA = RG.COLA, self.tmp, self.tmp

    def tearDown(self):
        RG.COLA = RA.COLA = self._cola

    def test_reemplazo_ok_cambia_guion_y_eps_y_reinicia_render(self):
        d, g = pieza(self.tmp)
        i = next(i for i, e in enumerate(g["escenas"]) if e["h"] == "jambo")
        viejo = g["escenas"][i]["v"]
        nuevo = viejo + " ¡Qué pasa, loco!" if len(viejo.split()) <= 10 else viejo
        r = RG.aplicar("900_jambo_prueba", {"reemplazos": [{"buscar": viejo, "v": nuevo, "emo": "chulea"}], "motivo": "t"})
        self.assertTrue(r["ok"], r)
        g2, e2, p2 = (json.load(open(f"{d}/{f}.json")) for f in ("guion", "eps", "post"))
        self.assertEqual(g2["escenas"][i]["v"], nuevo)
        self.assertEqual(e2[0]["escenas"][i]["v"], nuevo)
        self.assertEqual(e2[0]["escenas"][i]["emo"], "chulea")
        self.assertIs(p2["renderizado"], False)
        for k in ("_video_externo_usado", "asset"):
            self.assertNotIn(k, p2)
        self.assertEqual(len(p2["_rescates"]), 1)
        self.assertFalse(os.path.exists(f"{d}/calidad.json"))
        self.assertFalse(os.path.exists(f"{d}/control_audio.json"))
        self.assertEqual(p2["_calidad_previa"]["nota"], 80)

    def test_texto_inexistente_o_repetido_no_cambia_nada(self):
        d, g = pieza(self.tmp)
        antes = open(f"{d}/guion.json").read()
        r = RG.aplicar("900_jambo_prueba", {"reemplazos": [{"buscar": "no existe esta frase", "v": "x"}], "motivo": "t"})
        self.assertFalse(r["ok"])
        self.assertEqual(open(f"{d}/guion.json").read(), antes)

    def test_validador_rechaza_y_no_se_escribe(self):
        d, g = pieza(self.tmp)
        antes = open(f"{d}/guion.json").read()
        j = next(e["v"] for e in g["escenas"] if e["h"] == "jambo")
        r = RG.aplicar("900_jambo_prueba", {"reemplazos": [{"buscar": j, "v": "Hola. " * 30}], "motivo": "t"})
        self.assertFalse(r["ok"])
        self.assertTrue(r["motivos"])
        self.assertEqual(open(f"{d}/guion.json").read(), antes)
        self.assertTrue(os.path.exists(f"{d}/calidad.json"))

    def test_tope_de_rescates(self):
        d, g = pieza(self.tmp)
        p = json.load(open(f"{d}/post.json"))
        p["_rescates"] = [{}] * RG.MAX_RESCATES
        json.dump(p, open(f"{d}/post.json", "w"))
        j = next(e["v"] for e in g["escenas"] if e["h"] == "jambo")
        self.assertFalse(RG.aplicar("900_jambo_prueba", {"reemplazos": [{"buscar": j, "v": j}], "motivo": "t"})["ok"])
        self.assertEqual(RA.candidatas(), [])

    def test_candidatas_solo_motivos_de_guion(self):
        pieza(self.tmp)
        self.assertEqual([c["pid"] for c in RA.candidatas()], ["900_jambo_prueba"])
        d, _ = pieza(self.tmp, "901_jambo_render")
        json.dump({"aprobado": False, "motivos": ["huecos sin voz de 4 s en el montaje"]}, open(f"{d}/calidad.json", "w"))
        json.dump({"aprobado": True}, open(f"{d}/control_audio.json", "w"))
        self.assertEqual([c["pid"] for c in RA.candidatas()], ["900_jambo_prueba"])

    def test_agente_con_cliente_falso_reintenta_tras_rechazo_del_validador(self):
        d, g = pieza(self.tmp)
        j = next(e["v"] for e in g["escenas"] if e["h"] == "jambo")
        llamadas = []

        def tool(input_):
            return types.SimpleNamespace(type="tool_use", name="proponer_cambios", id=f"t{len(llamadas)}", input=input_)

        respuestas = [[tool({"reemplazos": [{"buscar": j, "v": "Hola. " * 30}], "motivo": "mal"})],
                      [tool({"reemplazos": [{"buscar": j, "v": j, "emo": "chulea"}], "motivo": "bien"})]]

        class Msgs:
            def create(self, **kw):
                llamadas.append(kw["messages"][-1])
                return types.SimpleNamespace(content=respuestas[len(llamadas) - 1])

        cliente = types.SimpleNamespace(messages=Msgs())
        res = RA.rescatar(cliente, "sis", RA.candidatas()[0])
        self.assertTrue(res["ok"], res)
        self.assertEqual(len(llamadas), 2)
        self.assertTrue(llamadas[1]["content"][0].get("is_error"))


if __name__ == "__main__":
    unittest.main()

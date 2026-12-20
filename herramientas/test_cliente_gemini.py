import io, json, os, sys, unittest, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cliente_gemini as CG

HERR = [{"name": "proponer_cambios", "description": "x", "input_schema": {"type": "object", "additionalProperties": False, "properties": {
    "motivo": {"type": "string"}, "reemplazos": {"type": "array", "maxItems": 2, "items": {"type": "object", "properties": {"buscar": {"type": "string"}}, "required": ["buscar"]}}}, "required": ["motivo"]}}]


def respuesta_llamada(args):
    return {"candidates": [{"content": {"parts": [{"functionCall": {"name": "proponer_cambios", "args": args}, "thoughtSignature": "FIRMA"}]}}]}


class T(unittest.TestCase):
    def setUp(self):
        CG._ULTIMO[:] = []
        CG._ROTOR = type("R", (), {"siguiente": lambda s, m, p=(): None if 1 in p else (1, "AIzaFAKE0000000000000000000000"), "hay_claves": lambda s: True,
                                   "cuota_agotada": lambda s, h, m: None, "invalida": lambda s, h: None})()

    def test_llamada_y_vuelta_con_firma(self):
        cuerpos = []
        def http(modelo, clave, body):
            cuerpos.append(body)
            return respuesta_llamada({"motivo": "ok"}) if len(cuerpos) == 1 else {"candidates": [{"content": {"parts": [{"text": "fin"}]}}]}
        c = CG.crear(http)
        r = c.messages.create(model="x", system="sis", tools=HERR, messages=[{"role": "user", "content": "hola"}])
        ll = [b for b in r.content if b.type == "tool_use"]
        self.assertEqual(ll[0].name, "proponer_cambios"); self.assertEqual(ll[0].input, {"motivo": "ok"})
        esq = cuerpos[0]["tools"][0]["functionDeclarations"][0]["parameters"]
        self.assertNotIn("additionalProperties", esq); self.assertEqual(esq["properties"]["reemplazos"]["maxItems"], 2)
        self.assertEqual(cuerpos[0]["toolConfig"]["functionCallingConfig"]["mode"], "ANY")
        msgs = [{"role": "user", "content": "hola"}, {"role": "assistant", "content": r.content},
                {"role": "user", "content": [{"type": "tool_result", "tool_use_id": ll[0].id, "content": "NO aplicado", "is_error": True}]}]
        r2 = c.messages.create(system="sis", tools=HERR, messages=msgs)
        self.assertEqual(r2.content[0].text, "fin")
        c2 = cuerpos[1]["contents"]
        self.assertEqual(c2[1]["parts"][0]["thoughtSignature"], "FIRMA")
        self.assertEqual(c2[2]["parts"][0]["functionResponse"]["name"], "proponer_cambios")
        self.assertIn("error", c2[2]["parts"][0]["functionResponse"]["response"])

    def test_sin_herramientas_pide_json(self):
        cuerpos = []
        def http(m, k, b):
            cuerpos.append(b); return {"candidates": [{"content": {"parts": [{"text": "{}"}]}}]}
        r = CG.crear(http).messages.create(system="s", messages=[{"role": "user", "content": "q"}])
        self.assertEqual(r.content[0].text, "{}"); self.assertEqual(cuerpos[0]["generationConfig"]["responseMimeType"], "application/json")

    def test_cuota_pasa_al_siguiente_modelo_y_no_filtra_clave(self):
        usados = []
        def http(m, k, b):
            usados.append(m)
            if len(usados) == 1:
                raise urllib.error.HTTPError("u", 429, "x", {}, io.BytesIO(b'{"error":"quota exceeded key=AIzaFAKE0000000000000000000000"}'))
            return respuesta_llamada({"motivo": "ok"})
        r = CG.crear(http).messages.create(system="s", tools=HERR, messages=[{"role": "user", "content": "q"}])
        self.assertEqual(len(usados), 2); self.assertNotEqual(usados[0], usados[1]); self.assertEqual(r.content[0].type, "tool_use")

    def test_error_no_recuperable_lleva_status_sin_clave(self):
        def http(m, k, b):
            raise urllib.error.HTTPError("u", 400, "x", {}, io.BytesIO(b'bad key=AIzaFAKE0000000000000000000000'))
        with self.assertRaises(CG.ErrorGemini) as cm:
            CG.crear(http).messages.create(system="s", tools=HERR, messages=[{"role": "user", "content": "q"}])
        self.assertEqual(cm.exception.status_code, 400); self.assertNotIn("AIzaFAKE", str(cm.exception))


if __name__ == "__main__":
    unittest.main()

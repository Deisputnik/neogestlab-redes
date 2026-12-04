"""Pruebas de la audición de ElevenLabs (04/12/2026): filtro de español de España, puntuación y elección de 3 candidatas por personaje. Sin red."""
import os, sys, unittest

HERR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERR)
import audicion_eleven as A


def v(vid, nombre, genero, edad, acento, locale="es-ES", desc="", uso="", origen="biblioteca", idioma="es"):
    return A.ficha({"voice_id": vid, "public_owner_id": "dueno", "name": nombre, "gender": genero, "age": edad, "accent": acento, "locale": locale, "language": idioma, "descriptive": desc, "use_case": uso}, origen)


class AudicionElevenTest(unittest.TestCase):
    def test_solo_espana(self):
        self.assertTrue(A.es_de_espana(v("1", "A", "male", "middle_aged", "castilian")))
        self.assertTrue(A.es_de_espana(v("2", "B", "male", "middle_aged", "andalusian", locale="")))
        self.assertFalse(A.es_de_espana(v("3", "C", "male", "middle_aged", "mexican", locale="es-MX")))
        self.assertFalse(A.es_de_espana(v("4", "D", "male", "middle_aged", "american", locale="en-US", idioma="en")))
        self.assertFalse(A.es_de_espana(v("5", "E", "male", "middle_aged", "", locale="", idioma="es")))   # sin acento declarado: no se asume España
        self.assertTrue(A.es_de_espana(v("6", "F", "male", "middle_aged", "peninsular", locale="")))
        self.assertTrue(A.es_de_espana(v("7", "G", "female", "middle_aged", "", locale="es-ES")))
        # voz de otro acento solo «verificada» en es-ES: no vale (primera audición: salieron voces latinas, británicas y americanas)
        falsa = A.ficha({"voice_id": "8", "name": "H", "accent": "latin american", "language": "es", "verified_languages": [{"language": "es", "accent": "castilian", "locale": "es-ES"}]}, "biblioteca")
        self.assertFalse(A.es_de_espana(falsa))
        self.assertFalse(A.es_de_espana(v("9", "I", "female", "young", "standard", locale="es-ES")))

    def test_puntua_genero_y_andaluz(self):
        hombre = v("1", "A", "male", "middle_aged", "andalusian", desc="raspy street")
        mujer = v("2", "B", "female", "middle_aged", "castilian", desc="bossy authoritative")
        self.assertIsNone(A.puntua("rosa", hombre))
        self.assertIsNone(A.puntua("jambo", mujer))
        castellano = v("3", "C", "male", "middle_aged", "castilian", desc="raspy street")
        self.assertGreater(A.puntua("jambo", hombre), A.puntua("jambo", castellano))

    def test_elegir_tres_por_personaje_sin_repetir(self):
        f = []
        for i in range(10):
            f.append(v(f"m{i}", f"Hombre{i}", "male", "middle_aged", "castilian", desc="raspy confident"))
            f.append(v(f"f{i}", f"Mujer{i}", "female", "middle_aged", "castilian", desc="bossy raspy sassy"))
        f.append(v("x", "Latino", "male", "middle_aged", "mexican", locale="es-MX", desc="raspy"))
        sel = A.elegir(f)
        ids = [x[1]["id"] for l in sel.values() for x in l]
        self.assertEqual(set(sel), {"rosa", "felipe", "sindy", "concha", "jambo"})
        self.assertTrue(all(len(l) == 3 for l in sel.values()))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertNotIn("x", ids)

    def test_replicas_en_rango_y_coste_bajo_tope(self):
        for pj, r in A.REPLICAS.items():
            self.assertTrue(60 <= len(r["texto"]) <= 90, pj)
        self.assertLessEqual(sum(len(A.texto_tts(p, r["texto"])) for p, r in A.REPLICAS.items()) * 3, A.TOPE_CARACTERES)

    def test_pintas_lleva_ceceo_y_el_resto_texto_tal_cual(self):
        self.assertEqual(A.texto_tts("rosa", A.REPLICAS["rosa"]["texto"]), A.REPLICAS["rosa"]["texto"])
        j = A.texto_tts("jambo", A.REPLICAS["jambo"]["texto"])
        self.assertNotEqual(j, A.REPLICAS["jambo"]["texto"])
        self.assertIn("z", j)

    def test_replicas_existen_en_los_guiones(self):
        import json
        for carpeta, pj in [("562_jambo_termostato_grados_congelados", "rosa"), ("562_jambo_termostato_grados_congelados", "felipe"), ("562_jambo_termostato_grados_congelados", "sindy"), ("569_jambo_baliza_v16_coche", "jambo"), ("552_jambo_factura_agua_cisterna", "concha")]:
            ruta = next((r for r in (os.path.join(os.path.dirname(HERR), d, carpeta, "guion.json") for d in ("cola", "publicados")) if os.path.exists(r)), "")
            if not ruta:
                self.skipTest("el guion ya se publicó y salió de cola/")
            self.assertIn(A.REPLICAS[pj]["texto"], [e["v"] for e in json.load(open(ruta, encoding="utf-8"))["escenas"]])


if __name__ == "__main__":
    unittest.main()

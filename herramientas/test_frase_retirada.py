import unittest

from frase_retirada import limpiar, tiene_frase

C = "Todo un mundo de apps, hecho para ti."


class Limpiar(unittest.TestCase):
    def test_variantes_publicadas(self):
        casos = {
            "A.\nPide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso → https://x.app/solicitar?app=medicator&src=instagram\nB":
                "A.\n%s https://neogestlab.com/?app=medicator&src=youtube\nB" % C,
            "Pide tu prueba gratuita: sin tarjeta, sin datos bancarios y sin compromiso. Enlace en el perfil.": C + " Enlace en el perfil.",
            "Gato. Pide tu prueba gratuita: https://x.app/solicitar?src=youtube · Web: neogestlab.com":
                "Gato. %s https://neogestlab.com/?src=youtube · Web: neogestlab.com" % C,
            "Solicita información gratuita: sin tarjeta, sin datos bancarios y sin compromiso.": C,
            "Pruébala gratis: 2 facturas al mes, sin permanencia. Enlace en el perfil.": C + " Enlace en el perfil.",
            "Pide tu prueba gratuita de Gestión Integral 7D: sin tarjeta, sin datos bancarios y sin compromiso → https://x/solicitar?app=a":
                "%s https://neogestlab.com/?app=a&src=youtube" % C,
            "Fin.\nPide tu prueba gratuita, sin tarjeta y sin compromiso.\n#tag": "Fin.\n%s\n#tag" % C,
        }
        for antes, despues in casos.items():
            self.assertEqual(limpiar(antes, "youtube"), despues, antes)
            self.assertFalse(tiene_frase(despues))

    def test_no_toca_la_historia(self):
        for t in ("Felipe acepta una prueba gratis y le cobran.", "Pruébala gratis. Enlace en el perfil.", "Tienes que solicitar cita.", ""):
            self.assertEqual(limpiar(t, "facebook"), t)


if __name__ == "__main__":
    unittest.main()

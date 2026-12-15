"""Voces gratuitas (edge-tts) elegibles en el laboratorio: id -> (voz, ajuste de velocidad %, ajuste de tono). Las usan el borrador (gen_borrador.py) y la prueba de voz (voz_prueba.py)."""
VOCES_NUEVAS = {"hombre": ("es-ES-AlvaroNeural", 0, 0), "hombre_grave": ("es-ES-AlvaroNeural", -8, -14),
                "mujer": ("es-ES-ElviraNeural", 0, 0), "mujer_joven": ("es-ES-XimenaNeural", 4, 2), "mujer_mayor": ("es-ES-ElviraNeural", -8, -4),
                "mx_hombre": ("es-MX-JorgeNeural", 0, 0), "mx_mujer": ("es-MX-DaliaNeural", 0, 0), "ar_hombre": ("es-AR-TomasNeural", 0, 0), "ar_mujer": ("es-AR-ElenaNeural", 0, 0),
                "co_hombre": ("es-CO-GonzaloNeural", 0, 0), "co_mujer": ("es-CO-SalomeNeural", 0, 0), "cl_hombre": ("es-CL-LorenzoNeural", 0, 0), "cl_mujer": ("es-CL-CatalinaNeural", 0, 0)}
# voz del borrador del padre de Rosa (en el flujo solo tiene ElevenLabs): hombre mayor, grave y algo lento. Provisional.
VOZ_PADRE = ("es-ES-AlvaroNeural", -10, -16)

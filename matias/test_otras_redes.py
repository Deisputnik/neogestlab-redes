import otras_redes as redes


def test_solo_canales_de_matias():
    assert redes.es_nuestro({"service": "tiktok", "name": "matiasytuia"})
    assert redes.es_nuestro({"service": "facebook", "name": "Matías, tu experto en IA"})
    assert not redes.es_nuestro({"service": "instagram", "name": "neogestlab"})
    assert not redes.es_nuestro({"service": "instagram", "name": "filosofiaenloshuesos"})


def test_usa_release_y_clave_propias():
    assert redes.base.RELEASE == "matias" and redes.base.CLAVES == ("BUFFER_API_KEY_MATIAS",)

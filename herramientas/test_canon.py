"""Canon de El Jambo: el guion de la hipnosis que rechazó el dueño el 31/12/2026 tiene que fallar."""
import canon

RECHAZADO = {"titulo_fijo": "CUANDO TU SUEGRO HACE UN CURSO DE HIPNOSIS", "moraleja": "Por ahorrar veinte euros, le ha regalado novio a su hija.", "escenas": [
    {"h": "jambo", "t": "¿Tu suegro hace cursos? Mira el mío.", "p": ["jambo"]},
    {"h": "padre", "t": "Hipnosis, nene: palmada y olvidas a mi Rosa.", "p": ["padre", "jambo"]},
    {"h": "jambo", "t": "¿Qué Rosa, jefe?", "p": ["jambo", "padre"]},
    {"h": "padre", "t": "¡Acuérdate, coño! ¡Que es tu novia!", "p": ["padre", "jambo"]},
    {"h": "jambo", "t": "¿Mi novia? Dicho queda, suegro. Ya subo.", "p": ["jambo", "padre"]},
    {"h": "neo", "t": "Por ahorrar veinte euros, le ha regalado novio a su hija.", "p": ["neo"]}]}


def esc(h, t, p, **k):
    return {"h": h, "t": t, "p": p, **k}


def test_el_guion_rechazado_falla():
    m = " | ".join(canon.errores(RECHAZADO))
    for palabra in ("suegro", "novia", "novio", "jefe"):
        assert f"«{palabra}»" in m
    assert canon.avisos(RECHAZADO)


def test_la_novia_de_felipe_es_legal():
    assert not canon.errores({"escenas": [esc("felipe", "Mi novia no me deja.", ["felipe"]), esc("novia", "¡Friega, cariño!", ["novia"])]})


def test_gesto_con_el_padre_mirando():
    g = {"quien": "jambo", "que": "mira de reojo y se arregla el pelo", "tonteo": True}
    assert canon.avisos({"escenas": [esc("jambo", "Ya subo.", ["jambo", "padre"], gesto=g)]})
    assert not canon.avisos({"escenas": [esc("jambo", "Ya subo.", ["jambo", "padre"], gesto={**g, "padre_mira": False})]})


def test_fichero_de_canon():
    assert "TONTEO SUTIL" in canon.bloque()

"""Invitados (25/12/2026): calendario, reglas del guion y, sobre todo, que un fallo de su voz no pare ni retrase el capítulo."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from unittest import mock

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import gemini_claves as GC
import invitados as I
import preparar_listos as PL
import reparto_eleven as RE
import trama_nene as TN
import voces_para_cola as VC

GEN = os.path.join(AQUI, "estudio", "gen_episodios.py")


def esc(e, h, v, p):
    return {"e": e, "h": h, "v": v, "t": v, "p": p, "emo": "seco"}


def episodio():
    return {"slug": "999_prueba", "set": "salon3d", "hora": 18, "capitulo": 221, "moraleja": "Todo se ve desde la ventana.",
            "titulo_fijo": "CUANDO DESAPARECE LA TELE", "sin_casa": True,
            "escenas": [esc("gancho", "felipe", "No está la tele.", ["felipe", "rosa"]), esc("gag", "rosa", "Yo no he sido.", ["rosa", "felipe"]),
                        esc("remate", "ojopollo", "Se la llevó tu primo.", ["ojopollo", "felipe"])]}


def sin_invitado(t, ep):
    t.assertNotIn("ojopollo", json.dumps([[e.get("h"), e.get("p")] for e in ep["escenas"]]))


class Reglas(unittest.TestCase):
    def test_calendario(self):
        self.assertEqual(I.turno(221), "ojopollo")
        self.assertIsNone(I.turno(220))
        self.assertEqual((I.turno(230), I.turno(239), I.turno(242)), ("anfeta", "ruskis", "nino"))
        for c in range(200, 400):
            q = I.turno(c)
            if q:
                self.assertGreaterEqual(c, I.INVITADOS[q]["desde"])
                self.assertIsNone(I.turno(c + 1))
                self.assertFalse(TN.centrado(c), c)   # en los capítulos de la trama solo hablan el Nene, Rosa y el padre
        self.assertEqual(min(c for c in range(200, 400) if I.turno(c) == "anfeta"), 230)

    def test_guion(self):
        ep = episodio()
        self.assertEqual(I.validar(ep), [])
        self.assertTrue(I.validar({**ep, "capitulo": 219}))          # antes de su alta
        self.assertTrue(I.validar({**ep, "capitulo": 222}))          # no es su turno
        self.assertEqual(I.validar({**ep, "capitulo": 100, "rehecho_de": "600_x"}), [])   # lo rehecho no cambia
        dos = episodio()
        dos["escenas"].append(esc("gag", "ojopollo", "Y otra cosa.", ["ojopollo"]))
        self.assertTrue(I.validar(dos))                              # habla una sola vez
        mudo = episodio(); mudo["capitulo"] = 242
        mudo["escenas"][2] = esc("remate", "nino", "Hola.", ["nino"])
        self.assertTrue(I.validar(mudo))

    def test_sin_invitados_no_cambia_nada(self):
        ep = {"escenas": [esc("gag", "rosa", "Hola.", ["rosa"])], "capitulo": 100}
        self.assertIs(I.efectivo(ep), ep)
        self.assertEqual(I.validar(ep), [])

    def test_relevo(self):
        ep = I.efectivo(episodio())
        sin_invitado(self, ep)
        self.assertEqual(ep["escenas"][2]["h"], "felipe")
        self.assertEqual([e["v"] for e in ep["escenas"]], [e["v"] for e in episodio()["escenas"]])   # el texto no cambia
        self.assertEqual(I.efectivo(episodio(), {2})["escenas"][2]["h"], "ojopollo")

    def test_elevenlabs_cubre_el_capitulo(self):
        c = {"voces": {q: "v" for q in ("rosa", "felipe")}}
        self.assertTrue(RE.cubiertos(episodio(), c))
        self.assertFalse(RE.solo_eleven(episodio()))


class Fallos(unittest.TestCase):
    """Cada forma de fallar acaba igual: el capítulo está completo sin el invitado."""

    def setUp(self):
        self.antes = os.getcwd(); self.d = tempfile.mkdtemp(); os.chdir(self.d)
        os.makedirs("cola/999_prueba/voces"); os.makedirs("equipo/control")
        json.dump([episodio()], open("cola/999_prueba/eps.json", "w"))
        self.env = mock.patch.dict(os.environ, {"GEMINI_API_KEY": "uno", "GEMINI_API_KEY_2": "dos"}); self.env.start()
        self.gasto = mock.patch.object(GC, "GASTO", f"{self.d}/equipo/control/gemini_gasto.json"); self.gasto.start()

    def tearDown(self):
        self.gasto.stop(); self.env.stop(); os.chdir(self.antes); shutil.rmtree(self.d)

    def gh(self, *a):
        return mock.Mock(returncode=1)

    def preparar(self, correr):
        with mock.patch.object(I, "generar", lambda n, ep: self.generar(n, ep, correr)):
            I.preparar_voces(["999_prueba"], VC.leer_eps_crudo, lambda n: "h", self.gh)

    generar = staticmethod(I.generar)

    def test_voz_que_revienta_no_lanza_y_no_insiste(self):
        llamadas = []

        def correr(pedido, out, env):
            llamadas.append(env)
            raise subprocess.TimeoutExpired("voces_gemini", 150)
        for _ in range(5):
            self.preparar(correr)
        self.assertEqual(len(llamadas), I.MAX_INTENTOS)
        for env in llamadas:
            self.assertNotIn("GEMINI_API_KEY", env)        # la clave 1 no se toca
            self.assertEqual(env["GEMINI_API_KEY_2"], "dos")
        self.assertEqual(I.con_audio("999_prueba"), set())
        ep = VC.cargar_ep("999_prueba")
        sin_invitado(self, ep)
        self.assertEqual(VC.necesarias(ep), [0, 1, 2])     # la frase se le pide al relevo
        json.dump({f"999_{i}": {} for i in range(3)}, open("cola/999_prueba/voces/999_voces.json", "w"))
        self.assertTrue(PL.voces_completas("999_prueba")[0])

    def test_solo_clave_1_no_se_usa(self):
        del os.environ["GEMINI_API_KEY_2"]
        llamadas = []
        self.preparar(lambda *a: llamadas.append(a))
        self.assertEqual(llamadas, [])

    def test_error_de_su_voz_no_agota_las_claves_del_reparto(self):
        def correr(pedido, out, env):
            presentes = GC.leer_claves(env)
            e = GC.cargar(env["GEMINI_GASTO_FILE"], presentes)
            GC.registrar(e, 2, peticiones=1, invalida=True, agotada=True)
            GC.guardar(e, presentes, env["GEMINI_GASTO_FILE"])
        self.preparar(correr)
        dos = GC.cargar(GC.GASTO, GC.leer_claves())["claves"]["2"]
        self.assertEqual(dos["peticiones"], 1)
        self.assertFalse(dos.get("invalida") or dos.get("agotada"))

    def test_voz_correcta(self):
        def correr(pedido, out, env):
            open(f"{out}/999_2.mp3", "wb").write(b"x")
            json.dump({"999_2": {"quien": "ojopollo", "archivo": "999_2.mp3", "duration": 2, "words": []}}, open(f"{out}/999_voces.json", "w"))
            json.dump({}, open(f"{out}/informe.json", "w"))
        self.preparar(correr)
        self.assertEqual(I.con_audio("999_prueba"), {2})
        self.assertEqual(VC.necesarias(VC.cargar_ep("999_prueba")), [0, 1])
        json.dump({"999_0": {}, "999_1": {}}, open("cola/999_prueba/voces/999_voces.json", "w"))
        self.assertTrue(PL.voces_completas("999_prueba")[0])

    def montar(self, eleven, con_voz):
        out = f"{self.d}/out{int(eleven)}{int(con_voz)}"; os.makedirs(out)
        json.dump([episodio()], open(f"{out}/eps.json", "w"))
        voz = {"duration": 1.0, "words": [{"w": "a", "s": 0, "e": 1}]}
        env = {**os.environ, "NEO_VOZ": "gemini"}
        if eleven:
            env["REPARTO_VOZ"] = "eleven"
        else:
            json.dump({f"999_{i}": voz for i in range(3)}, open(f"{out}/999_voces.json", "w"))
            env["VOCES_PREFAB"] = f"{out}/999_voces.json"
        if con_voz:
            open(f"{out}/inv_999_2.mp3", "wb").write(b"x")
            json.dump({"replicas": {"999_2": {**voz, "archivo": "inv_999_2.mp3"}}}, open(f"{out}/invitado.json", "w"))
        r = subprocess.run([sys.executable, GEN, f"{out}/eps.json", out], cwd=os.path.join(AQUI, ".."), env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        return [s for s in json.load(open(f"{out}/999.json"))["scenes"] if s.get("voice")]

    def test_montaje_con_y_sin_su_voz(self):
        for eleven in (False, True):
            con = self.montar(eleven, True)[2]
            self.assertEqual(con["voice"]["speaker"], "ojopollo")
            self.assertTrue(con["voice"]["url"].endswith("inv_999_2.mp3"))
            sin = self.montar(eleven, False)
            self.assertEqual(len(sin), 3)
            self.assertNotIn("ojopollo", json.dumps(sin))

    def test_orquestador_no_se_queda_esperando(self):
        """Voces Gemini sin entrada para la escena del invitado: con su audio pasa al render; sin él, tampoco borra nada si la dijo el relevo."""
        repo = os.path.join(AQUI, "..")
        os.symlink(AQUI, "herramientas")
        os.makedirs("render/estudio/scripts"); os.makedirs("bin")
        open("render/estudio/scripts/render.mjs", "w").write("process.exit(9);\n")   # basta con llegar hasta aquí
        open("bin/gh", "w").write("#!/bin/sh\nexit 0\n"); os.chmod("bin/gh", 0o755)
        voz = {"duration": 1.0, "words": [{"w": "a", "s": 0, "e": 1}]}
        for con_voz in (True, False):
            json.dump({}, open("cola/999_prueba/post.json", "w"))
            json.dump({f"999_{i}": voz for i in range(2 if con_voz else 3)}, open("cola/999_prueba/voces/999_voces.json", "w"))
            for f in ("invitado.json", "inv_999_2.mp3"):
                if os.path.exists(f"cola/999_prueba/voces/{f}"):
                    os.remove(f"cola/999_prueba/voces/{f}")
            if con_voz:
                open("cola/999_prueba/voces/inv_999_2.mp3", "wb").write(b"x")
                json.dump({"replicas": {"999_2": {**voz, "archivo": "inv_999_2.mp3"}}}, open("cola/999_prueba/voces/invitado.json", "w"))
            env = {**os.environ, "PATH": f"{self.d}/bin:{os.environ['PATH']}", "NEO_PREGENERADO": "1", "ELEVENLABS_API_KEY": "x", "REPARTO_VOZ": "gemini"}
            r = subprocess.run(["node", os.path.join(repo, "render", "orquestar_episodios.mjs"), "999_prueba"], env=env, capture_output=True, text=True, timeout=120)
            post = json.load(open("cola/999_prueba/post.json"))
            self.assertIn("código 9", post.get("_error_render", ""), r.stdout + r.stderr)
            self.assertNotIn("_espera_voz", post)

    def test_artefacto_listos_lleva_su_voz(self):
        open("pregen.mjs", "w").write("process.exit(0);\n")
        json.dump({"_reparto_voz": "eleven"}, open("cola/999_prueba/post.json", "w"))
        shutil.rmtree("cola/999_prueba/voces"); os.makedirs("cola/999_prueba/invitado")
        open("cola/999_prueba/invitado/inv_999_2.mp3", "wb").write(b"x")
        json.dump({"replicas": {"999_2": {"duration": 1, "words": [], "archivo": "inv_999_2.mp3"}}}, open("cola/999_prueba/invitado/invitado.json", "w"))
        with mock.patch.object(PL, "DEST", f"{self.d}/listos"), mock.patch.object(PL, "GEN", GEN), mock.patch.object(PL, "PREGEN", f"{self.d}/pregen.mjs"), \
                mock.patch.object(RE, "activo", lambda *a: True):
            self.assertEqual(PL.preparar(), ["999_prueba"])
        self.assertEqual(sorted(os.listdir("listos/999_prueba/voces")), ["inv_999_2.mp3", "invitado.json", "reparto_eleven.txt"])


if __name__ == "__main__":
    unittest.main()

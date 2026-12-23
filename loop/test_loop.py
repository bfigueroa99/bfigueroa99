"""Pruebas de loop/loop.py y de la guardia. Cada guarda se prueba inyectándole la violación que dice ver.

No leen el reloj real (pasan --ahora / LOOP_AHORA) ni el entorno de quien las corre, y no dejan basura.
"""
import argparse
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


loop = cargar("loop_cc", AQUI / "loop.py")
guardia = cargar("guardia_cc", RAIZ / ".claude/hooks/guardia.py")

AHORA = "2026-12-14T12:00:00Z"
ENV_GIT = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
ENV_GIT.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
               GIT_COMMITTER_DATE="2026-12-14T11:00:00Z", GIT_AUTHOR_DATE="2026-12-14T11:00:00Z")


def g(cwd, *args):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=ENV_GIT)
    if r.returncode != 0:
        raise AssertionError(f"git {args}: {r.stderr}")
    return r.stdout.strip()


def entrada(n, modo, rinde="producto", revision="subagente", fecha="2026-12-10", **extra):
    campos = {"Qué": "x", "Por qué": "y", "Verificación": "z", "Rinde": rinde, "Skills": "ninguna",
              "Revisión": revision, "Issues": "sin pedidos", "PR": f"#{n}"}
    campos.update(extra)
    return {"n": n, "modo": modo, "fecha": fecha, "campos": campos}


class Bitacora(unittest.TestCase):
    TEXTO = """# Bitácora

## Loop 1 · PROYECTOS · 2026-12-14
- Qué: algo
- Por qué: porque
- Verificación: python3 loop/loop.py puerta → VERDE
- Rinde: producto
- Skills: ninguna
- Revisión: subagente
- Issues: sin pedidos
- PR: #12

## Loop 2 · CORRECCION (retoma) · 2026-12-15
- Qué: otro
- Rinde: nada
"""

    def test_lee_entradas_y_campos(self):
        es = loop.entradas(self.TEXTO)
        self.assertEqual([e["n"] for e in es], [1, 2])
        self.assertEqual(es[1]["modo"], "CORRECCION")
        self.assertEqual(es[0]["campos"]["PR"], "#12")
        self.assertEqual(loop.faltas_entrada(es[0]), [])

    def test_entrada_incompleta_se_rechaza(self):
        faltas = loop.faltas_entrada(loop.entradas(self.TEXTO)[1])
        self.assertTrue(any("Verificación" in f for f in faltas))
        self.assertTrue(any("PR" in f for f in faltas))

    def test_valores_fuera_de_lista(self):
        e = entrada(3, "PROYECTOS", rinde="mucho", revision="ninguna", PR="12")
        faltas = " ".join(loop.faltas_entrada(e))
        self.assertIn("Rinde", faltas)
        self.assertIn("Revisión", faltas)
        self.assertIn("#K", faltas)
        self.assertIn("modo desconocido", " ".join(loop.faltas_entrada(entrada(4, "INVENTADO"))))


class Turno(unittest.TestCase):
    def test_rama_propia_va_primero(self):
        modo, _ = loop.elegir_modo([], ["loop/3"], [{"number": 1, "title": "t"}], True)
        self.assertEqual(modo, "RAMAS")

    def test_pedido_antes_que_la_deuda(self):
        modo, motivo = loop.elegir_modo([], [], [{"number": 7, "title": "Suma un capítulo de grafos"}], True)
        self.assertEqual(modo, "PEDIDO")
        self.assertIn("#7", motivo)

    def test_primera_iteracion_toma_el_de_mas_peso(self):
        self.assertEqual(loop.elegir_modo([], [], [], True)[0], "PROYECTOS")

    def test_deuda_rota_los_modos(self):
        ents = [entrada(1, "PROYECTOS"), entrada(2, "CORRECCION"), entrada(3, "PROYECTOS")]
        # AUTOMATIZACION y META nunca: deuda (3+4)*1 = 7 (gana la primera); CORRECCION: 1 × 2 = 2; PROYECTOS: 0
        self.assertEqual(loop.elegir_modo(ents, [], [], True)[0], "AUTOMATIZACION")

    def test_trabajo_ajeno_va_despues_de_las_ramas_propias_y_antes_que_los_pedidos(self):
        modo, motivo = loop.elegir_modo([], [], [{"number": 6, "title": "t"}], True, ["rama claude/loop5 sin PR"])
        self.assertEqual(modo, "INTEGRA")
        self.assertIn("claude/loop5", motivo)
        self.assertEqual(loop.elegir_modo([], ["loop/2"], [], True, ["rama claude/loop5 sin PR"])[0], "RAMAS")

    def test_clasificar_ajenas(self):
        prs = [
            {"number": 1, "state": "closed", "base": {"ref": "master"}, "head": {"ref": "ccr-banner", "sha": "a1"}},
            {"number": 5, "state": "closed", "base": {"ref": "dev"}, "head": {"ref": "claude/nifty", "sha": "b1"}},
            {"number": 8, "state": "open", "base": {"ref": "dev"}, "head": {"ref": "claude/abierta", "sha": "k1"}},
            {"number": 9, "state": "open", "base": {"ref": "dev"}, "head": {"ref": "loop/4", "sha": "c1"}},
        ]
        ramas = [("dev", "d0"), ("master", "m0"), ("ccr-banner", "a2"), ("claude/nifty", "b1"), ("claude/abierta", "k1"),
                 ("claude/loop5", "e1"), ("claude/vieja", "f1"), ("claude/juzgada", "g1"), ("loop/4", "c1")]
        veredictos = {"claude/juzgada": {"sha": "g1", "veredicto": "MUERTO", "motivo": "superada"}}
        res = loop.clasificar_ajenas(ramas, prs, veredictos, ["master", "dev"], {"claude/vieja", "ccr-banner"})
        self.assertEqual(res, ["PR #8 (claude/abierta)", "rama claude/loop5 sin PR"])

    def test_un_modo_seco_no_se_elige_por_deuda(self):
        secos = {"PROYECTOS": "x", "META": "y"}
        self.assertEqual(loop.elegir_modo([], [], [], True, [], secos)[0], "CORRECCION")
        ents = [entrada(1, "PROYECTOS"), entrada(2, "CORRECCION"), entrada(3, "PROYECTOS")]
        self.assertEqual(loop.elegir_modo(ents, [], [], True, [], {"AUTOMATIZACION": "sin workflows"})[0], "META")

    def test_todos_secos_es_reposo_y_un_pedido_igual_corre(self):
        todos = {m: "x" for m in loop.MODOS}
        self.assertEqual(loop.elegir_modo([], [], [], True, [], todos)[0], "REPOSO")
        self.assertEqual(loop.elegir_modo([], [], [{"number": 6, "title": "t"}], True, [], todos)[0], "PEDIDO")

    def test_reposo_tras_dos_sin_valor_y_sin_cambios(self):
        ents = [entrada(1, "PROYECTOS", rinde="nada"), entrada(2, "CORRECCION", rinde="loop")]
        self.assertEqual(loop.elegir_modo(ents, [], [], False)[0], "REPOSO")
        self.assertNotEqual(loop.elegir_modo(ents, [], [], True)[0], "REPOSO")
        self.assertNotEqual(loop.elegir_modo(ents, [], [{"number": 2, "title": "t"}], False)[0], "REPOSO")

    def test_merge_ajeno_despierta_el_reposo(self):
        self.assertTrue(loop.es_del_loop("Loop 4 · CORRECCION: el enlace del portafolio (#20)"))
        self.assertTrue(loop.es_del_loop("Merge pull request #20 from bfigueroa99/loop/4"))
        self.assertTrue(loop.es_del_loop("loop 5: reclamo"))
        self.assertFalse(loop.es_del_loop("Merge pull request #2 from bfigueroa99/dot/ejemplos-ejecutados-20261211-1238"))
        self.assertFalse(loop.es_del_loop("Reorganiza la portada"))

    def test_pedidos_solo_de_confianza_y_sin_freno(self):
        issues = [
            {"number": 1, "title": "a", "author_association": "NONE", "labels": []},
            {"number": 2, "title": "b", "author_association": "OWNER", "labels": [{"name": "loop:necesita-humano"}]},
            {"number": 3, "title": "c", "author_association": "OWNER", "labels": [], "pull_request": {}},
            {"number": 5, "title": "e", "author_association": "COLLABORATOR", "labels": []},
            {"number": 4, "title": "d", "author_association": "OWNER", "labels": []},
        ]
        self.assertEqual([i["number"] for i in loop.pedidos_abiertos(issues)], [4, 5])


class ModosSecos(unittest.TestCase):
    """La fuente de cada modo se lee de origin/dev: sin ella, la deuda no lo elige (LOOP.md §2)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        remoto = t / "r.git"
        g(t, "init", "-q", "--bare", "-b", "dev", str(remoto))
        self.w = t / "w"
        g(t, "clone", "-q", str(remoto), str(self.w))
        (self.w / "loop").mkdir()
        (self.w / "loop/LECCIONES.md").write_text("# Lecciones\n\nL-1 · visto 1 · algo → regla · ev\n")
        (self.w / "README.md").write_text("perfil\n")

    def tearDown(self):
        self.tmp.cleanup()

    def secos(self):
        g(self.w, "add", "-A")
        g(self.w, "commit", "-q", "--allow-empty", "-m", "estado")
        g(self.w, "push", "-q", "origin", "HEAD:dev")
        g(self.w, "fetch", "-q", "origin")
        with mock.patch.dict(os.environ, ENV_GIT):
            return loop.modos_secos(self.w)

    def fusiona(self, rama, asunto, adentro):
        g(self.w, "checkout", "-q", "-B", rama)
        g(self.w, "commit", "-q", "--allow-empty", "-m", adentro)
        g(self.w, "checkout", "-q", "-B", "dev", "origin/dev")
        g(self.w, "merge", "-q", "--no-ff", "-m", asunto, rama)
        g(self.w, "push", "-q", "origin", "HEAD:dev")
        g(self.w, "fetch", "-q", "origin")

    def ajenos(self, n):
        with mock.patch.dict(os.environ, ENV_GIT):
            return loop.cambios_ajenos_desde(n, self.w)

    def test_los_commits_de_una_rama_del_loop_no_son_ajenos(self):
        self.secos()
        self.fusiona("otra", "Merge pull request #1 from yo/otra", "Rescata la portada")
        self.fusiona("loop/1", "Loop 1 · PROYECTOS: suma X (#2)", "Suma X al README")
        self.fusiona("loop/2", "Merge pull request #3 from yo/loop/2", "Corrige un alt")
        self.assertFalse(self.ajenos(1))  # lo ajeno llegó antes, aunque fuera el mismo día
        self.fusiona("otra2", "Merge pull request #4 from yo/otra2", "Cambia la portada")
        self.assertTrue(self.ajenos(1))
        self.assertTrue(self.ajenos(9))

    def test_sin_workflows_ni_lecciones_repetidas(self):
        self.assertEqual(set(self.secos()), {"AUTOMATIZACION", "META"})

    def test_un_workflow_le_da_fuente_a_automatizacion(self):
        (self.w / ".github/workflows").mkdir(parents=True)
        (self.w / ".github/workflows/ci.yml").write_text("on: push\n")
        self.assertNotIn("AUTOMATIZACION", self.secos())

    def test_una_leccion_vista_dos_veces_le_da_fuente_a_meta_hasta_que_es_guarda(self):
        leccion = "\nL-2 · visto 2 · el turno repitió\nun modo → regla · ev\n"
        (self.w / "loop/LECCIONES.md").write_text("# Lecciones\n" + leccion)
        self.assertNotIn("META", self.secos())
        (self.w / "loop/LECCIONES.md").write_text("# Lecciones\n" + leccion.replace("ev\n", "ev · ya es guarda\n"))
        self.assertIn("META", self.secos())

    def test_lo_que_no_se_pudo_leer_no_es_seco(self):
        with mock.patch.dict(os.environ, ENV_GIT):
            self.assertEqual(loop.modos_secos(self.w), {})  # sin origin/dev todavía


class Validador(unittest.TestCase):
    def test_el_repo_pasa(self):
        with mock.patch.dict(os.environ, {"SKILLSF99": ""}):
            self.assertEqual(loop.validar(RAIZ), [])

    def copia(self, d):
        for ruta in ("LOOP.md", ".claude/skills/iteracion/SKILL.md", ".claude/settings.json", ".claude/hooks/guardia.py",
                     "loop/loop.py", "loop/BITACORA.md", "loop/LECCIONES.md", "loop/puerta_base.json",
                     "loop/protegidas.json", "loop/test_loop.py"):
            p = Path(d, ruta)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((RAIZ / ruta).read_bytes())

    def test_ve_la_tabla_de_modos_distinta(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            p = Path(d, "LOOP.md")
            p.write_text(p.read_text(encoding="utf-8").replace("| **META** | 1 |", "| **META** | 4 |"), encoding="utf-8")
            self.assertTrue(any("tabla de modos" in e for e in loop.validar(Path(d))))

    def test_ve_el_prompt_podrido(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            p = Path(d, "LOOP.md")
            t = p.read_text(encoding="utf-8").replace("Nadie mira:", "Corre cada 6 h (trig_abc). Nadie mira:")
            p.write_text(t, encoding="utf-8")
            errores = " ".join(loop.validar(Path(d)))
            self.assertIn("se pudre", errores)

    def test_ve_la_guardia_sin_registrar_y_permisos_flojos(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            Path(d, ".claude/settings.json").write_text(json.dumps({"permissions": {"deny": []}}), encoding="utf-8")
            errores = " ".join(loop.validar(Path(d)))
            self.assertIn("guardia", errores)
            self.assertIn("--force", errores)

    def test_ve_una_ruta_y_una_orden_que_no_existen(self):
        with tempfile.TemporaryDirectory() as d:
            self.copia(d)
            p = Path(d, ".claude/skills/iteracion/SKILL.md")
            p.write_text(p.read_text(encoding="utf-8") + "\nLee `loop/NOEXISTE.md` y corre `python3 loop/loop.py volar`.\n", encoding="utf-8")
            errores = " ".join(loop.validar(Path(d)))
            self.assertIn("NOEXISTE", errores)
            self.assertIn("volar", errores)

    def test_ve_una_skill_que_no_esta_en_el_catalogo(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as sf:
            self.copia(d)
            Path(sf, "skills").mkdir()
            with mock.patch.dict(os.environ, {"SKILLSF99": sf}):
                self.assertTrue(any("tabla de skills" in e for e in loop.validar(Path(d))))


class Reclamar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        self.remoto = t / "remoto.git"
        g(t, "init", "-q", "--bare", "-b", "dev", str(self.remoto))
        self.a = t / "a"
        g(t, "clone", "-q", str(self.remoto), str(self.a))
        Path(self.a, "x").write_text("x")
        g(self.a, "add", "x")
        g(self.a, "commit", "-q", "-m", "inicio")
        g(self.a, "push", "-q", "origin", "HEAD:dev")
        self.b = t / "b"
        g(t, "clone", "-q", str(self.remoto), str(self.b))

    def tearDown(self):
        self.tmp.cleanup()

    def reclamar(self, repo, sesion):
        a = argparse.Namespace(modo="CORRECCION", repo=str(repo), ahora=AHORA)
        out = io.StringIO()
        with mock.patch.dict(os.environ, {**ENV_GIT, "LOOP_SESION": sesion}), redirect_stdout(out):
            return loop.cmd_reclamar(a), out.getvalue().strip()

    def test_dos_sesiones_no_comparten_numero(self):
        self.assertEqual(self.reclamar(self.a, "s-a"), (0, "loop/1"))
        self.assertEqual(self.reclamar(self.b, "s-b"), (0, "loop/2"))

    def test_la_propia_se_retoma(self):
        self.reclamar(self.a, "s-a")
        codigo, salida = self.reclamar(self.a, "s-a")
        self.assertEqual(codigo, loop.RETOMAR)
        self.assertIn("loop/1", salida)

    def test_ajena_vigente_y_varada(self):
        self.reclamar(self.a, "s-a")
        g(self.b, "fetch", "-q", "origin")
        with mock.patch.dict(os.environ, {"LOOP_SESION": "s-b"}):
            vigente = loop.clasificar_ramas(argparse.Namespace(ahora=AHORA), self.b)
            vencida = loop.clasificar_ramas(argparse.Namespace(ahora="2026-12-15T12:00:00Z"), self.b)
        self.assertEqual(len(vigente["vigentes"]), 1)
        self.assertEqual(vigente["varadas"], [])
        self.assertEqual(vencida["varadas"], ["loop/1"])

    def test_un_clon_de_una_sola_rama_ve_las_ramas_del_loop(self):
        # `git clone --depth 1` deja remote.origin.fetch solo para su rama: ni `git fetch origin` ni
        # `git fetch origin dev` traen dev ni loop/N. Sin el refspec explícito, «c» volvía a tomar loop/1, el push
        # chocaba tres veces y salía Ocupada.
        self.assertEqual(self.reclamar(self.a, "s-a"), (0, "loop/1"))
        g(self.a, "push", "-q", "origin", "HEAD:master")
        c = Path(self.tmp.name) / "c"
        g(Path(self.tmp.name), "clone", "-q", "--single-branch", "-b", "master", str(self.remoto), str(c))
        g(c, "fetch", "-q", "origin", "dev")
        self.assertIsNone(loop.ref("origin/dev", c))  # así llega el clon de la sesión
        self.assertEqual(self.reclamar(c, "s-c"), (0, "loop/2"))
        with mock.patch.dict(os.environ, ENV_GIT):
            loop.traer(c)
        self.assertEqual([r for _, r, _ in loop.ramas_loop(c)], ["loop/1", "loop/2"])
        self.assertIsNotNone(loop.ref("origin/dev", c))

    def test_sin_sesion_no_reclama(self):
        a = argparse.Namespace(modo="CORRECCION", repo=str(self.a), ahora=AHORA)
        env = {k: v for k, v in ENV_GIT.items() if k not in ("LOOP_SESION", "CLAUDE_CODE_SESSION_ID")}
        with mock.patch.dict(os.environ, env, clear=True), redirect_stdout(io.StringIO()):
            self.assertEqual(loop.cmd_reclamar(a), loop.ENTORNO)


class Perfil(unittest.TestCase):
    """El paso `perfil`: cada guarda se prueba con la violación que dice ver."""

    SANO = ('<a href="https://ejemplo.cl"><img src="banner.jpg" alt="Banner" /></a>\n'
            '[correo](mailto:a@b.cl) y [notas](AGENTS.md#ramas) y [arriba](#hola)\n')

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Path(self.tmp.name)
        (self.r / "banner.jpg").write_bytes(b"x")
        (self.r / "AGENTS.md").write_text("x", encoding="utf-8")
        self.escribe(self.SANO)

    def tearDown(self):
        self.tmp.cleanup()

    def escribe(self, texto):
        (self.r / "README.md").write_text(texto, encoding="utf-8")

    def test_el_perfil_del_repo_pasa(self):
        self.assertEqual(loop.revisar_perfil(RAIZ), [])

    def test_un_perfil_sano_pasa(self):
        self.assertEqual(loop.revisar_perfil(self.r), [])

    def test_sin_readme(self):
        (self.r / "README.md").unlink()
        self.assertIn("no existe", " ".join(loop.revisar_perfil(self.r)))

    def test_imagen_sin_alt_o_con_alt_vacio(self):
        self.escribe('<img src="banner.jpg" />\n<img src="banner.jpg" alt="  " />\n')
        self.assertEqual(len([f for f in loop.revisar_perfil(self.r) if "sin alt" in f]), 2)

    def test_imagen_local_que_no_existe(self):
        (self.r / "banner.jpg").unlink()
        self.assertIn("imagen local que no existe: banner.jpg", " ".join(loop.revisar_perfil(self.r)))

    def test_enlace_http_plano(self):
        self.escribe(self.SANO + '<a href="http://x.cl">x</a> [y](http://y.cl)\n')
        self.assertEqual(len([f for f in loop.revisar_perfil(self.r) if "no es https" in f]), 2)

    def test_enlace_local_que_no_existe(self):
        self.escribe(self.SANO + "[cv](CV.pdf)\n")
        self.assertIn("enlace local que no existe: CV.pdf", " ".join(loop.revisar_perfil(self.r)))

    def test_texto_de_relleno(self):
        for relleno in ("Agrega aquí tus proyectos", "TODO: la tabla", "lorem ipsum dolor"):
            self.escribe(self.SANO + relleno + "\n")
            self.assertIn("texto de relleno", " ".join(loop.revisar_perfil(self.r)), relleno)
        self.escribe(self.SANO + "Todo, con su ficha, está en el portafolio\n")
        self.assertEqual(loop.revisar_perfil(self.r), [])


class Pruebas(unittest.TestCase):
    def test_que_cuenta_como_prueba(self):
        self.assertTrue(loop.es_prueba("tests/test_verificar_perfil.py"))
        self.assertTrue(loop.es_prueba("loop/test_loop.py"))
        self.assertFalse(loop.es_prueba("scripts/verificar_perfil.py"))
        self.assertFalse(loop.es_prueba("loop/protest_x.py"))

    def test_busca_en_tests(self):
        with tempfile.TemporaryDirectory() as d:
            for ruta in ("tests/test_b.py", "otra/test_c.py", "tests/a.py"):
                q = Path(d, ruta)
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_text("")
            self.assertEqual(loop.archivos_prueba(Path(d)), ["tests/test_b.py"])

    def test_sin_pruebas_vale_solo_con_base_cero(self):
        with mock.patch.object(loop, "archivos_prueba", return_value=[]):
            self.assertEqual(loop.paso_pruebas({"pruebas": 0})[0], "verde")
            self.assertEqual(loop.paso_pruebas({"pruebas": 3})[0], "rojo")

    def test_trinquete_y_prueba_roja(self):
        with tempfile.TemporaryDirectory() as d:
            q = Path(d, "tests/test_x.py")
            q.parent.mkdir()
            q.write_text("def test_a():\n    assert True\n\ndef test_b():\n    assert True\n")
            with mock.patch.object(loop, "RAIZ", Path(d)):
                if not loop.hay_pytest():
                    self.assertEqual(loop.paso_pruebas({"pruebas": 0})[0], "entorno")
                    return
                self.assertEqual(loop.paso_pruebas({"pruebas": 2})[0], "verde")
                self.assertEqual(loop.paso_pruebas({"pruebas": 3})[0], "rojo")
                q.write_text("def test_a():\n    assert False\n")
                self.assertEqual(loop.paso_pruebas({"pruebas": 0})[0], "rojo")


class Frontera(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        remoto = t / "r.git"
        g(t, "init", "-q", "--bare", "-b", "dev", str(remoto))
        self.w = t / "w"
        g(t, "clone", "-q", str(remoto), str(self.w))
        (self.w / "loop").mkdir()
        (self.w / "tests").mkdir()
        (self.w / "loop/loop.py").write_text("v1")
        (self.w / "tests/test_a.py").write_text("t")
        g(self.w, "add", ".")
        g(self.w, "commit", "-q", "-m", "inicio")
        g(self.w, "push", "-q", "origin", "HEAD:dev")
        g(self.w, "fetch", "-q", "origin")

    def tearDown(self):
        self.tmp.cleanup()

    def frontera(self):
        with mock.patch.object(loop, "RAIZ", self.w), mock.patch.dict(os.environ, ENV_GIT):
            return loop.paso_frontera()

    def test_sin_tocar_pasa(self):
        self.assertEqual(self.frontera()[0], "verde")

    def test_tocar_la_puerta_pide_frontera(self):
        (self.w / "loop/loop.py").write_text("v2")
        g(self.w, "commit", "-q", "-am", "cambia la puerta")
        self.assertEqual(self.frontera()[0], "rojo")
        g(self.w, "commit", "-q", "--allow-empty", "-m", "nota\n\nFrontera: afloja nada, suma un paso")
        self.assertEqual(self.frontera()[0], "verde")

    def test_borrar_pruebas_pide_frontera_y_lo_sin_commitear_cuenta(self):
        (self.w / "tests/test_a.py").unlink()
        self.assertEqual(self.frontera()[0], "rojo")


class Guardia(unittest.TestCase):
    RAMAS = ["master", "dev"]
    FRENA = [
        "git push --force origin loop/3",
        "git push -f origin loop/3",
        "git push origin +HEAD:loop/3",
        "git push origin HEAD:master",
        "git push origin HEAD:refs/heads/master",
        "git push origin HEAD:heads/dev",
        "git push origin master",
        "git push origin :master",
        "git push --delete origin dev",
        "git push --mirror origin",
        "git push --all origin",
        "git push origin 'HEAD:ma*'",
        "git push origin",
        "git -c alias.p=push p origin master",
        "git -c core.hooksPath=/dev/null commit -m x",
        "git config remote.origin.push HEAD:master",
        "git commit --no-verify -m x",
        "git commit -nm x",
        "git reset --hard origin/dev",
        "bash -lc 'git push origin HEAD:master'",
        "sh -c \"git push -f origin x\"",
        "{ git push origin HEAD:master; }",
        "if true; then git push origin HEAD:master; fi",
        "! git push origin HEAD:dev",
        "echo `git push origin HEAD:master`",
        "echo $(git push -f origin x)",
        "echo origin | xargs git push --force",
        "timeout -k 5 60 git push origin HEAD:master",
        "env A=1 git push origin HEAD:master",
        "cd /tmp && git push origin HEAD:master",
        "true || git push --force origin x",
        "rm -rf /",
        "rm -rf ~",
        "rm -r .git",
        "rm -fr ../x/.git",
        "git push --forc origin x",
        "git push --mirr origin",
        "git push --no-verify origin HEAD:loop/3",
        "git push origin HEAD",
        "git push",
        "gh api -X POST /v1/code/triggers # create_trigger",
    ]
    PASA = [
        "git push -u origin HEAD:loop/3",
        "git push -u origin loop/3",
        "git push --force-with-lease origin HEAD:loop/3",
        "git status",
        "git log --oneline origin/master",
        "git fetch origin master",
        "git checkout -B loop-base origin/dev",
        "git commit -m 'Corrige el enlace del portafolio (#12)' -F msg.txt",
        "rm -rf dist",
        "python3 -m pytest -q",
        "echo 'git push --force' > nota.txt",
    ]

    def test_frena(self):
        for c in self.FRENA:
            with self.subTest(c=c):
                self.assertIsNotNone(guardia.motivo(c, self.RAMAS), c)

    def test_pasa(self):
        for c in self.PASA:
            with self.subTest(c=c):
                self.assertIsNone(guardia.motivo(c, self.RAMAS), c)

    def test_tareas_programadas_y_mcp(self):
        self.assertIsNotNone(guardia.revisar({"tool_name": "mcp__claude-code-remote__create_trigger", "tool_input": {}}))
        self.assertIsNotNone(guardia.revisar({"tool_name": "mcp__github__push_files", "tool_input": {"branch": "master"}}))
        self.assertIsNone(guardia.revisar({"tool_name": "mcp__github__push_files", "tool_input": {"branch": "loop/4"}}))

    def test_como_hook(self):
        ruta = RAIZ / ".claude/hooks/guardia.py"
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        env["CLAUDE_PROJECT_DIR"] = str(RAIZ)
        mal = subprocess.run([sys.executable, str(ruta)], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push -f origin x"}}),
                             capture_output=True, text=True, env=env)
        self.assertEqual(mal.returncode, 2)
        self.assertIn("forzado", mal.stderr)
        bien = subprocess.run([sys.executable, str(ruta)], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git status"}}),
                              capture_output=True, text=True, env=env)
        self.assertEqual(bien.returncode, 0)
        rota = subprocess.run([sys.executable, str(ruta)], input="no es json", capture_output=True, text=True, env=env)
        self.assertEqual(rota.returncode, 0)
        self.assertIn("dejo pasar", rota.stderr)


if __name__ == "__main__":
    unittest.main()

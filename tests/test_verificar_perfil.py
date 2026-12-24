"""Pruebas de scripts/verificar_perfil.py (unittest; también corren con pytest)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("verificar_perfil", RAIZ / "scripts" / "verificar_perfil.py")
vp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vp)

WF_BIEN = """on:
  schedule:
    - cron: "0 */12 * * *"
permissions: {}
jobs:
  a:
    steps:
      - uses: org/accion@0123456789abcdef0123456789abcdef01234567 # v1
      - uses: ./local
"""


class RepoTemporal(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        (self.raiz / ".github" / "workflows").mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def escribir(self, ruta, texto):
        p = self.raiz / ruta
        p.write_text(texto, encoding="utf-8")
        return p


class PruebasReadme(RepoTemporal):
    def test_readme_correcto(self):
        self.escribir("banner.jpg", "x")
        self.escribir("README.md", '<img src="banner.jpg" alt="Banner" /> [p](https://a.cl) <a href="mailto:a@b.cl">c</a>')
        self.assertEqual(vp.revisar_readme(self.raiz), [])

    def test_img_sin_alt(self):
        self.escribir("README.md", '<img src="https://x.cl/a.png" />')
        self.assertIn("sin alt", vp.revisar_readme(self.raiz)[0])

    def test_imagen_local_inexistente(self):
        self.escribir("README.md", '<img src="falta.png" alt="a" />')
        self.assertIn("no existe", vp.revisar_readme(self.raiz)[0])

    def test_imagen_de_otro_servicio(self):
        # Si ese servicio se cae o está bloqueado, el perfil queda con huecos.
        for texto in ('<img src="https://img.shields.io/badge/Python-3776AB" alt="Python" />',
                      "![Python](https://img.shields.io/badge/Python-3776AB)",
                      '<picture><source srcset="https://x.cl/a.png 2x" /></picture>'):
            with self.subTest(texto=texto):
                self.escribir("README.md", texto)
                errores = vp.revisar_readme(self.raiz)
                self.assertEqual(len(errores), 1, errores)
                self.assertIn("imagen de otro servicio", errores[0])

    def test_srcset_local_inexistente(self):
        self.escribir("a.jpg", "x")
        self.escribir("README.md", '<picture><source media="(max-width: 600px)" srcset="falta.jpg 1x, a.jpg 2x" />'
                                   '<img src="a.jpg" alt="a" /></picture>')
        errores = vp.revisar_readme(self.raiz)
        self.assertEqual(len(errores), 1, errores)
        self.assertIn("falta.jpg", errores[0])

    def test_enlace_local_inexistente(self):
        self.escribir("LEEME.md", "# A")
        self.escribir("README.md", '## Arriba\n<a href="falta.md">x</a> [y](otra/falta.md#seccion) [z](LEEME.md#a) [w](#arriba)')
        errores = vp.revisar_readme(self.raiz)
        self.assertEqual(len(errores), 2, errores)
        self.assertTrue(all("enlace local que no existe" in e for e in errores))

    def test_enlace_http_plano(self):
        self.escribir("README.md", '<a href="http://inseguro.cl">x</a> [y](http://otro.cl)')
        self.assertEqual(len(vp.revisar_readme(self.raiz)), 2)


    def test_ancla_sin_encabezado(self):
        self.escribir("LEEME.md", "# Hola")
        self.escribir("README.md", "## Sobre mí\n## ¿Qué hace?\n## Sobre mí\n"
                                   "[a](#sobre-mí) [b](#sobre-mí-1) [c](#qué-hace) [d](#sobre-mí-2) [f](#sobre-m%C3%AD) [e](LEEME.md#chao)")
        errores = vp.revisar_readme(self.raiz)
        self.assertEqual(len(errores), 2, errores)
        self.assertIn("#sobre-mí-2", errores[0])
        self.assertIn("LEEME.md#chao", errores[1])

    def test_anclas_de_encabezados_con_enlace_y_de_html(self):
        self.escribir("README.md", "## [supermcp](https://x.cl)\n<a id=\"arriba\"></a>\n```\n# instalar\n```\n<!--\n# oculto\n-->\n"
                                   "[a](#supermcp) [b](#arriba) [c](#instalar) [d](#oculto)")
        errores = vp.revisar_readme(self.raiz)
        self.assertEqual([e.split(": ")[-1] for e in errores], ["#instalar", "#oculto"])


class PruebasFichas(RepoTemporal):
    def setUp(self):
        super().setUp()
        (self.raiz / "proyectos").mkdir()
        self.escribir("README.md", "## Proyectos\n[a](proyectos/a.md)")

    def test_ancla_de_la_pagina_del_perfil(self):
        self.escribir("proyectos/a.md", f"# A\n[Volver]({vp.PERFIL}#proyectos) [Mal]({vp.PERFIL}#projects)")
        errores = vp.revisar_fichas(self.raiz)
        self.assertEqual([e.split("#")[-1] for e in errores], ["projects"], errores)

    def test_ficha_correcta(self):
        self.escribir("proyectos/a.md", "# A\n[Volver](../README.md#proyectos)")
        self.assertEqual(vp.revisar(self.raiz), [])

    def test_ficha_con_enlace_roto(self):
        # Lo relativo sale de la carpeta de la ficha: README.md desde proyectos/ no existe.
        self.escribir("proyectos/a.md", "# A\n[x](README.md) [y](../README.md#otra) [z](http://x.cl)")
        self.assertEqual(len(vp.revisar(self.raiz)), 3, vp.revisar(self.raiz))

    def test_imagen_de_una_ficha(self):
        self.escribir("en-la-raiz.png", "x")
        self.escribir("proyectos/a.md", '<img src="../en-la-raiz.png" alt="a" /> <img src="en-la-raiz.png" alt="b" />')
        self.assertEqual(vp.revisar(self.raiz), ["proyectos/a.md: imagen local que no existe: en-la-raiz.png"])

    def test_ficha_enlazada_de_otras_formas(self):
        self.escribir("proyectos/a.md", "# A")
        for texto in ('<a href="proyectos/a.md">A</a>', "[A](./proyectos/a.md)", "# T\n[A](proyectos/a.md#a)"):
            with self.subTest(texto=texto):
                self.escribir("README.md", texto)
                self.assertEqual(vp.revisar(self.raiz), [])
        self.escribir("README.md", "<!-- [A](proyectos/a.md) -->")
        self.assertEqual(len(vp.revisar(self.raiz)), 1)

    def test_ficha_sin_enlace_desde_el_readme(self):
        self.escribir("proyectos/a.md", "# A")
        self.escribir("proyectos/b.md", "# B")
        self.assertEqual(vp.revisar(self.raiz), ["proyectos/b.md: el README no enlaza esta ficha"])


class PruebasInsignias(RepoTemporal):
    def insignia(self, fondo, texto=""):
        (self.raiz / "insignias").mkdir(exist_ok=True)
        return self.escribir("insignias/a.svg", f'<svg><g><rect width="0" fill="#555"/><rect fill="{fondo}"/></g>'
                                                f'<g fill="#fff"><text x="1"{texto}>A</text></g></svg>')

    def test_contraste_de_referencia(self):
        self.assertAlmostEqual(vp.contraste("#000", "#ffffff"), 21)
        self.assertAlmostEqual(vp.contraste("#767676", "#fff"), 4.54, places=2)

    def test_texto_que_no_se_lee(self):
        # El naranjo de Git con texto blanco: 3,56 a 1.
        self.assertIn("contrasta 3.56", vp.revisar_insignia(self.insignia("#f05032"))[0])

    def test_texto_con_su_propio_color(self):
        self.assertEqual(vp.revisar_insignia(self.insignia("#f7df1e", ' fill="#333"')), [])
        self.assertEqual(len(vp.revisar_insignia(self.insignia("#f7df1e"))), 1)

    def test_insignia_que_no_se_puede_leer(self):
        (self.raiz / "insignias").mkdir()
        self.escribir("insignias/a.svg", "<svg></svg>")
        self.assertIn("no pude leer", vp.revisar_insignia(self.raiz / "insignias" / "a.svg")[0])
        # Un color con nombre no se mide: no puede pasar por el gris del primer <rect>.
        self.assertIn("no pude leer", vp.revisar_insignia(self.insignia("tomato"))[0])

    def test_la_revision_completa_mira_las_insignias(self):
        self.escribir("README.md", "# A")
        self.insignia("#777777")  # 4,48 a 1: apenas bajo el mínimo
        self.assertEqual(len(vp.revisar(self.raiz)), 1)
        self.insignia("#767676")  # 4,54 a 1
        self.assertEqual(vp.revisar(self.raiz), [])


class PruebasSub(RepoTemporal):
    def test_sub_que_se_puede_partir(self):
        self.escribir("README.md", "# A\n<sub>Python · Django</sub>")
        self.assertIn("se puede partir", vp.revisar_readme(self.raiz)[0])
        self.escribir("README.md", "# A\n<sub>Python&nbsp;·&nbsp;Django</sub>")
        self.assertEqual(vp.revisar_readme(self.raiz), [])


class PruebasWorkflow(RepoTemporal):
    def test_workflow_correcto(self):
        self.assertEqual(vp.revisar_workflow(self.escribir(".github/workflows/a.yml", WF_BIEN)), [])

    def test_cron_cada_minuto(self):
        wf = self.escribir(".github/workflows/a.yml", WF_BIEN.replace('"0 */12', '"* */12'))
        self.assertTrue(any("cada minuto" in e for e in vp.revisar_workflow(wf)))

    def test_accion_por_etiqueta(self):
        wf = self.escribir(".github/workflows/a.yml", WF_BIEN.replace("@0123456789abcdef0123456789abcdef01234567", "@v2.6.0"))
        self.assertTrue(any("sin fijar" in e for e in vp.revisar_workflow(wf)))

    def test_sin_permissions(self):
        wf = self.escribir(".github/workflows/a.yml", WF_BIEN.replace("permissions: {}\n", ""))
        self.assertTrue(any("permissions" in e for e in vp.revisar_workflow(wf)))


class PruebaRepoReal(unittest.TestCase):
    def test_este_repo_pasa(self):
        self.assertEqual(vp.revisar(RAIZ), [])


if __name__ == "__main__":
    unittest.main()

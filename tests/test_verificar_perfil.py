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
        self.escribir("LEEME.md", "x")
        self.escribir("README.md", '<a href="falta.md">x</a> [y](otra/falta.md#seccion) [z](LEEME.md#a) [w](#arriba)')
        errores = vp.revisar_readme(self.raiz)
        self.assertEqual(len(errores), 2, errores)
        self.assertTrue(all("enlace local que no existe" in e for e in errores))

    def test_enlace_http_plano(self):
        self.escribir("README.md", '<a href="http://inseguro.cl">x</a> [y](http://otro.cl)')
        self.assertEqual(len(vp.revisar_readme(self.raiz)), 2)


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

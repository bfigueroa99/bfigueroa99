#!/usr/bin/env python3
"""Revisa el README de perfil y los workflows sin dependencias (solo la biblioteca estándar).

Uso: python3 scripts/verificar_perfil.py [raíz-del-repo]
Sale con 0 si todo está bien y con 1 si hay problemas (los lista en stderr).

README.md:
  - toda <img> lleva alt no vacío;
  - toda imagen está en el repo: si la sirve otro y se cae, el perfil queda con huecos;
  - toda imagen local (src relativo, o en el srcset de un <source> de <picture>) existe en el repo;
  - todo enlace local (relativo, sin contar «#ancla») apunta a un archivo que existe;
  - los enlaces y fuentes son https:, mailto: o relativos (nada de http: plano).
.github/workflows/*.yml:
  - ningún cron corre cada minuto (campo de minutos "*" o "*/1");
  - toda acción externa (`uses:`) está fijada por un SHA de commit de 40 caracteres;
  - el workflow declara `permissions:` a nivel raíz.
"""
from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
CRON_RE = re.compile(r"""cron:\s*["']?([^"'\n#]+)""")
USES_RE = re.compile(r"""^\s*-?\s*uses:\s*["']?([^"'\s#]+)""", re.MULTILINE)
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)")
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")


class _Etiquetas(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.imgs: list[dict[str, str | None]] = []
        self.urls: list[str] = []
        self.srcset: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            self.imgs.append(a)
            if a.get("src"):
                self.urls.append(a["src"])
        if tag == "source" and a.get("srcset"):
            for candidata in a["srcset"].split(","):
                if candidata.split():
                    self.srcset.append(candidata.split()[0])
        if tag == "a" and a.get("href"):
            self.urls.append(a["href"])

    handle_startendtag = handle_starttag


def _es_relativa(url: str) -> bool:
    return not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) and not url.startswith("//")


def revisar_readme(raiz: Path) -> list[str]:
    readme = raiz / "README.md"
    if not readme.exists():
        return ["README.md no existe"]
    texto = readme.read_text(encoding="utf-8")
    p = _Etiquetas()
    p.feed(texto)
    errores = []
    for img in p.imgs:
        src = img.get("src") or "(sin src)"
        if not (img.get("alt") or "").strip():
            errores.append(f"README.md: <img> sin alt: {src[:60]}")
        if img.get("src") and _es_relativa(img["src"]) and not (raiz / img["src"].split("#")[0]).exists():
            errores.append(f"README.md: imagen local que no existe: {img['src']}")
    for src in p.srcset:
        if _es_relativa(src) and not (raiz / src.split("#")[0]).exists():
            errores.append(f"README.md: imagen local que no existe (srcset): {src}")
    imagenes = {img.get("src") for img in p.imgs} | set(p.srcset)
    for src in sorted({s for s in imagenes if s} | set(MD_IMG_RE.findall(texto))):
        if not _es_relativa(src):
            errores.append(f"README.md: imagen de otro servicio (guárdala en el repo): {src[:80]}")
    for url in p.urls + p.srcset + MD_LINK_RE.findall(texto):
        if url.startswith("#"):
            continue
        if _es_relativa(url):
            if url not in imagenes and not (raiz / url.split("#")[0]).exists():
                errores.append(f"README.md: enlace local que no existe: {url}")
            continue
        if not url.startswith(("https://", "mailto:")):
            errores.append(f"README.md: enlace que no es https ni mailto: {url[:80]}")
    return errores


def revisar_workflow(ruta: Path) -> list[str]:
    texto = ruta.read_text(encoding="utf-8")
    nombre = ruta.as_posix()
    errores = []
    for expr in CRON_RE.findall(texto):
        minuto = expr.split()[0] if expr.split() else ""
        if minuto in {"*", "*/1"}:
            errores.append(f"{nombre}: cron corre cada minuto: {expr.strip()!r}")
    for uses in USES_RE.findall(texto):
        if uses.startswith(("../", "./", "docker://")):
            continue
        ref = uses.rpartition("@")[2] if "@" in uses else ""
        if not SHA_RE.match(ref):
            errores.append(f"{nombre}: acción sin fijar por SHA: {uses}")
    if not re.search(r"^permissions:", texto, re.MULTILINE):
        errores.append(f"{nombre}: falta 'permissions:' a nivel raíz")
    return errores


def revisar(raiz: Path) -> list[str]:
    errores = revisar_readme(raiz)
    for wf in sorted((raiz / ".github" / "workflows").glob("*.y*ml")):
        errores += revisar_workflow(wf)
    return errores


def main(argv: list[str]) -> int:
    raiz = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    errores = revisar(raiz)
    for e in errores:
        print(e, file=sys.stderr)
    print("perfil: ok" if not errores else f"perfil: {len(errores)} problema(s)")
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

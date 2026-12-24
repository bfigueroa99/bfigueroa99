#!/usr/bin/env python3
"""Revisa el README de perfil y los workflows sin dependencias (solo la biblioteca estándar).

Uso: python3 scripts/verificar_perfil.py [raíz-del-repo]
Sale con 0 si todo está bien y con 1 si hay problemas (los lista en stderr).

README.md y las fichas de proyectos/*.md:
  - toda <img> lleva alt no vacío;
  - toda imagen está en el repo: si la sirve otro y se cae, el perfil queda con huecos;
  - toda imagen local (src relativo, o en el srcset de un <source> de <picture>) existe en el repo;
  - todo enlace local (relativo, sin contar «#ancla») apunta a un archivo que existe;
  - toda «#ancla» de este repo, o de la página del perfil, tiene su encabezado;
  - toda ficha de proyectos/ está enlazada desde el README;
  - los enlaces y fuentes son https:, mailto: o relativos (nada de http: plano);
  - un <sub> no se parte en dos líneas (va con &nbsp;): GitHub le da alto de línea 0 y se monta sobre el texto de abajo.
insignias/*.svg:
  - el texto contrasta con su fondo al menos 4,5 a 1 (WCAG 1.4.3).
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
from urllib.parse import unquote

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
CRON_RE = re.compile(r"""cron:\s*["']?([^"'\n#]+)""")
USES_RE = re.compile(r"""^\s*-?\s*uses:\s*["']?([^"'\s#]+)""", re.MULTILINE)
CONTRASTE_MINIMO = 4.5
PERFIL = "https://github.com/bfigueroa99"  # la página que muestra el README.md de la raíz
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}){1,2}$")
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)")
TITULO_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*$", re.MULTILINE)
NO_ES_TEXTO_RE = re.compile(r"^(```|~~~).*?^\1|<!--.*?-->", re.MULTILINE | re.DOTALL)
SUB_RE = re.compile(r"<sub>(.*?)</sub>", re.DOTALL)
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")


class _Etiquetas(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.imgs: list[dict[str, str | None]] = []
        self.urls: list[str] = []
        self.srcset: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids |= {a[c] for c in ("id", "name") if a.get(c)}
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


def anclas(texto: str) -> set[str]:
    """Las anclas que GitHub le pone a cada encabezado: en minúsculas, sin signos y con guiones por espacios. Más los `id` del HTML."""
    texto = NO_ES_TEXTO_RE.sub("", texto)
    p = _Etiquetas()
    p.feed(texto)
    res: set[str] = set(p.ids)
    for titulo in TITULO_RE.findall(texto):
        titulo = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", titulo)  # de un enlace, solo su texto
        base = re.sub(r"[^\w\- ]", "", titulo.lower()).replace(" ", "-")
        ancla, n = base, 0
        while ancla in res:
            n += 1
            ancla = f"{base}-{n}"
        res.add(ancla)
    return res


def revisar_md(raiz: Path, nombre: str) -> list[str]:
    """Las imágenes y los enlaces de un Markdown; lo relativo se resuelve desde su carpeta, como en GitHub."""
    archivo = raiz / nombre
    if not archivo.exists():
        return [f"{nombre} no existe"]
    texto = archivo.read_text(encoding="utf-8")
    carpeta = archivo.parent
    p = _Etiquetas()
    p.feed(texto)
    errores = []
    for img in p.imgs:
        src = img.get("src") or "(sin src)"
        if not (img.get("alt") or "").strip():
            errores.append(f"{nombre}: <img> sin alt: {src[:60]}")
        if img.get("src") and _es_relativa(img["src"]) and not (carpeta / img["src"].split("#")[0]).exists():
            errores.append(f"{nombre}: imagen local que no existe: {img['src']}")
    for src in p.srcset:
        if _es_relativa(src) and not (carpeta / src.split("#")[0]).exists():
            errores.append(f"{nombre}: imagen local que no existe (srcset): {src}")
    for sub in SUB_RE.findall(NO_ES_TEXTO_RE.sub("", texto)):
        if re.search(r"[ \t\n]", sub):
            errores.append(f"{nombre}: <sub> que se puede partir (usa &nbsp;): {sub[:60]}")
    imagenes = {img.get("src") for img in p.imgs} | set(p.srcset)
    for src in sorted({s for s in imagenes if s} | set(MD_IMG_RE.findall(texto))):
        if not _es_relativa(src):
            errores.append(f"{nombre}: imagen de otro servicio (guárdala en el repo): {src[:80]}")
    for url in p.urls + p.srcset + MD_LINK_RE.findall(texto):
        if _es_relativa(url):
            if url in imagenes:
                continue
            ruta, _, ancla = url.partition("#")
            destino = carpeta / ruta if ruta else archivo
            if not destino.exists():
                errores.append(f"{nombre}: enlace local que no existe: {url}")
            elif ancla and destino.suffix == ".md" and unquote(ancla) not in anclas(destino.read_text(encoding="utf-8")):
                errores.append(f"{nombre}: ancla sin encabezado: {url}")
            continue
        pagina, _, ancla = url.partition("#")
        readme = raiz / "README.md"
        if ancla and pagina.rstrip("/") == PERFIL and readme.exists() \
                and unquote(ancla) not in anclas(readme.read_text(encoding="utf-8")):
            errores.append(f"{nombre}: ancla sin encabezado: {url}")
        if not url.startswith(("https://", "mailto:")):
            errores.append(f"{nombre}: enlace que no es https ni mailto: {url[:80]}")
    return errores


def revisar_readme(raiz: Path) -> list[str]:
    return revisar_md(raiz, "README.md")


def revisar_fichas(raiz: Path) -> list[str]:
    """Las fichas de proyectos/: sus enlaces, y que el README lleve a cada una."""
    readme = raiz / "README.md"
    texto = NO_ES_TEXTO_RE.sub("", readme.read_text(encoding="utf-8")) if readme.exists() else ""
    p = _Etiquetas()
    p.feed(texto)
    enlazadas = {e.split("#")[0].removeprefix("./") for e in p.urls + MD_LINK_RE.findall(texto)}
    errores = []
    for ficha in sorted((raiz / "proyectos").glob("*.md")):
        nombre = ficha.relative_to(raiz).as_posix()
        errores += revisar_md(raiz, nombre)
        if nombre not in enlazadas:
            errores.append(f"{nombre}: el README no enlaza esta ficha")
    return errores


def _luminancia(color: str) -> float:
    h = color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    canales = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canales)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(uno: str, otro: str) -> float:
    claro, oscuro = sorted((_luminancia(uno), _luminancia(otro)), reverse=True)
    return (claro + 0.05) / (oscuro + 0.05)


def revisar_insignia(ruta: Path) -> list[str]:
    """Una insignia de shields.io: el fondo es su último <rect> y el texto hereda el color del grupo si no trae otro."""
    svg = ruta.read_text(encoding="utf-8")
    nombre = f"insignias/{ruta.name}"
    fondos = re.findall(r'<rect\b[^>]*\bfill="([^"]*)"', svg)
    grupo = re.search(r'<g\b[^>]*\bfill="([^"]*)"', svg)
    textos = re.findall(r"<text\b[^>]*>", svg)
    propio = re.search(r'\bfill="([^"]*)"', textos[-1]) if textos else None
    texto = propio or grupo
    if not (fondos and textos and texto and HEX_RE.match(fondos[-1]) and HEX_RE.match(texto.group(1))):
        return [f"{nombre}: no pude leer sus colores (¿no es de shields.io, estilo flat-square?)"]
    color = texto.group(1)
    razon = contraste(fondos[-1], color)
    if razon < CONTRASTE_MINIMO:
        return [f"{nombre}: el texto {color} contrasta {razon:.2f} a 1 con {fondos[-1]}; hace falta {CONTRASTE_MINIMO}"]
    return []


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
    errores = revisar_readme(raiz) + revisar_fichas(raiz)
    for insignia in sorted((raiz / "insignias").glob("*.svg")):
        errores += revisar_insignia(insignia)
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

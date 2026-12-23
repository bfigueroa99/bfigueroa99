#!/usr/bin/env python3
"""Herramienta del loop de bfigueroa99 (el README de perfil de GitHub). Solo biblioteca estándar.

Órdenes: contexto, turno, issues, reclamar, puerta, cierre, fusionada, check, entorno.
Lo que decide lee la rama de integración remota (origin/dev); la puerta y el cierre leen el árbol de trabajo.
El protocolo es LOOP.md; esta herramienta es su parte ejecutable.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
INTEGRACION = "dev"
RELEASE = "master"
DUENO_REPO = "bfigueroa99/bfigueroa99"
BITACORA = "loop/BITACORA.md"
BASE_PUERTA = "loop/puerta_base.json"
VEREDICTOS = "loop/veredictos.json"
PROTEGIDAS = "loop/protegidas.json"
LECCIONES = "loop/LECCIONES.md"
VENCE_H = 6  # un reclamo vence antes del disparo siguiente que podría tomar el proyecto (la rotación da por perdida una corrida a las 6 h)

# La tabla de modos. LOOP.md §2 la repite y `check` comprueba que digan lo mismo.
MODOS = {
    "PROYECTOS": 3,       # la tabla de proyectos y la presentación dicen lo que los repos son hoy
    "CORRECCION": 2,      # español, datos, enlaces y accesibilidad de lo que ya está escrito
    "AUTOMATIZACION": 1,  # los workflows de .github/ (snake.yml) y sus comprobaciones
    "META": 1,            # el propio loop
}
ESPECIALES = ("REPARA", "RAMAS", "INTEGRA", "PEDIDO", "REPOSO")
CAMPOS = ("Qué", "Por qué", "Verificación", "Rinde", "Skills", "Revisión", "Issues", "PR")
RINDE = ("producto", "evidencia", "borde", "loop", "nada")
REVISION = ("subagente", "propia")
CONFIABLES = ("OWNER", "MEMBER", "COLLABORATOR")
ETIQ_FRENO = ("loop:ignorar", "loop:necesita-humano", "loop:en-curso")
PODRIDOS = (r"\btrig_\w+", r"\bsession_\w+", r"\bcron\b", r"cada \d+ ?h", r"\bloop/\d+\b", r"\bLoop \d+\b")
TOPE_PROMPT = 2500

# Códigos de salida
OK, ROJO, ENTORNO = 0, 1, 3
RETOMAR, OCUPADA, SIN_PERMISO, SIN_REMOTO = 10, 11, 12, 13


# ---------------------------------------------------------------- utilidades

def sh(*args: str, cwd: Path | None = None, timeout: int = 120) -> subprocess.CompletedProcess:
    return subprocess.run(list(args), cwd=cwd or RAIZ, capture_output=True, text=True, timeout=timeout)


def git(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return sh("git", *args, cwd=cwd)


def ahora(a) -> dt.datetime:
    v = getattr(a, "ahora", None) or os.environ.get("LOOP_AHORA")
    if v:
        return dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
    return dt.datetime.now(dt.timezone.utc)


TODAS = "+refs/heads/*:refs/remotes/origin/*"


def traer(cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Baja todas las ramas del remoto con su refspec explícito.

    Un clon de una sola rama (`git clone --depth 1`, el que trae la sesión) tiene `remote.origin.fetch` solo para su
    rama: ahí `git fetch origin` no ve `dev` ni las `loop/N`, y `git fetch origin dev` tampoco crea `origin/dev`.
    """
    return git("fetch", "-q", "--prune", "origin", TODAS, cwd=cwd)


def ref(nombre: str, cwd: Path | None = None) -> str | None:
    r = git("rev-parse", "--verify", "-q", nombre + "^{commit}", cwd=cwd)
    return r.stdout.strip() if r.returncode == 0 else None


def es_ancestro(a: str, b: str, cwd: Path | None = None) -> bool:
    return git("merge-base", "--is-ancestor", a, b, cwd=cwd).returncode == 0


def leer_remoto(ruta: str, cwd: Path | None = None) -> str:
    r = git("show", f"origin/{INTEGRACION}:{ruta}", cwd=cwd)
    return r.stdout if r.returncode == 0 else ""


def hay_pytest() -> bool:
    return sh(sys.executable, "-c", "import pytest").returncode == 0


def gh_api(ruta: str) -> tuple[object | None, str]:
    if not shutil.which("gh"):
        return None, "no hay gh"
    try:
        r = sh("gh", "api", ruta, timeout=60)
    except subprocess.TimeoutExpired:
        return None, f"gh api {ruta}: tiempo agotado"
    if r.returncode != 0:
        return None, f"gh api {ruta}: {(r.stderr or r.stdout).strip()[:200]}"
    try:
        return json.loads(r.stdout), ""
    except json.JSONDecodeError:
        return None, f"gh api {ruta}: respuesta que no es JSON"


# ---------------------------------------------------------------- bitácora

ENCABEZADO = re.compile(r"^## Loop (\d+) · ([A-ZÁÉÍÓÚ]+(?: \(retoma\))?) · (\d{4}-\d{2}-\d{2})\s*$", re.M)


def entradas(texto: str) -> list[dict]:
    """Las entradas de la bitácora, en orden, con sus campos."""
    res = []
    marcas = list(ENCABEZADO.finditer(texto))
    for i, m in enumerate(marcas):
        fin = marcas[i + 1].start() if i + 1 < len(marcas) else len(texto)
        cuerpo = texto[m.end():fin]
        campos = {}
        for c in re.finditer(r"^- ([^:\n]+): ?(.*)$", cuerpo, re.M):
            campos[c.group(1).strip()] = c.group(2).strip()
        res.append({"n": int(m.group(1)), "modo": m.group(2).split(" ")[0], "fecha": m.group(3), "campos": campos})
    return res


def faltas_entrada(e: dict) -> list[str]:
    f = []
    for c in CAMPOS:
        if not e["campos"].get(c):
            f.append(f"falta el campo «{c}»")
    r = e["campos"].get("Rinde", "")
    if r and r.split()[0].strip(".,;") not in RINDE:
        f.append(f"«Rinde» tiene que empezar por uno de: {', '.join(RINDE)}")
    v = e["campos"].get("Revisión", "")
    if v and v.split()[0].strip(".,;") not in REVISION:
        f.append(f"«Revisión» tiene que empezar por uno de: {', '.join(REVISION)}")
    pr = e["campos"].get("PR", "")
    if pr and not re.match(r"^#\d+\b", pr):
        f.append("«PR» tiene que ser #K")
    if e["modo"] not in MODOS and e["modo"] not in ESPECIALES:
        f.append(f"modo desconocido: {e['modo']}")
    return f


# ---------------------------------------------------------------- turno

def elegir_modo(ents: list[dict], ramas_propias: list[str], pedidos: list[dict], hay_cambios_ajenos: bool,
                ajenas: list[str] | None = None, secos: dict[str, str] | None = None) -> tuple[str, str]:
    """La escalera de LOOP.md §2, sin la base roja (eso lo decide la línea base de la iteración).

    `secos` son los modos sin fuente en dev (`modos_secos`): la deuda no los elige, porque no tienen sobre qué trabajar.
    """
    if ramas_propias:
        return "RAMAS", "rama propia sin fusionar: " + ", ".join(ramas_propias)
    if ajenas:
        return "INTEGRA", "trabajo ajeno al loop sin integrar: " + ", ".join(ajenas)
    if pedidos:
        p = pedidos[0]
        return "PEDIDO", f"issue #{p['number']} del dueño: {p['title']}"
    ult = [e["campos"].get("Rinde", "").split(" ")[0].strip(".,;") for e in ents[-2:]]
    if len(ult) == 2 and all(r in ("nada", "loop") for r in ult) and not hay_cambios_ajenos:
        return "REPOSO", "las dos últimas iteraciones no rindieron hacia fuera y dev no cambió desde entonces; despierta con un issue del dueño o un cambio en dev"
    total = len(ents)
    mejor, deuda_mejor = None, -1
    for m, peso in MODOS.items():
        if m in (secos or {}):
            continue
        idx = [i for i, e in enumerate(ents) if e["modo"] == m]
        desde = total - idx[-1] - 1 if idx else total + len(MODOS)
        deuda = desde * peso
        if deuda > deuda_mejor:
            mejor, deuda_mejor = m, deuda
    if mejor is None:
        return "REPOSO", "ningún modo tiene fuente en dev; despierta con un issue del dueño o un cambio en dev"
    return mejor, f"el modo con más deuda (iteraciones desde su última vez × peso = {deuda_mejor})"


def leccion_pendiente(texto: str) -> bool:
    """¿Hay en LECCIONES.md una lección vista dos veces o más que su línea no da por «ya es guarda» o «ya es prueba»?"""
    for bloque in re.split(r"\n(?=L-\d+ · )", texto):
        m = re.match(r"\s*L-\d+ · visto (\d+)", bloque)
        if m and int(m.group(1)) >= 2 and not re.search(r"ya es (guarda|prueba)", bloque):
            return True
    return False


def modos_secos(cwd: Path | None = None) -> dict[str, str]:
    """Los modos sin fuente en origin/dev, con su motivo (la columna «Tiene trabajo cuando» de LOOP.md §2).

    AUTOMATIZACION mira los workflows de .github/workflows/; META, una lección vista dos veces que espera su guarda.
    Lo que no se pudo leer no se da por seco.
    """
    secos = {}
    r = git("ls-tree", "--name-only", f"origin/{INTEGRACION}", ".github/workflows/", cwd=cwd)
    if r.returncode == 0 and not any(re.search(r"\.ya?ml$", x) for x in r.stdout.splitlines()):
        secos["AUTOMATIZACION"] = "no hay workflows en .github/workflows/"
    lecciones = git("show", f"origin/{INTEGRACION}:{LECCIONES}", cwd=cwd)
    if lecciones.returncode == 0 and not leccion_pendiente(lecciones.stdout):
        secos["META"] = "ninguna lección vista dos veces espera su guarda"
    return secos


def pedidos_abiertos(issues: list[dict]) -> list[dict]:
    res = []
    for i in issues:
        if "pull_request" in i:
            continue
        if i.get("author_association") not in CONFIABLES:
            continue
        etiquetas = {l["name"] if isinstance(l, dict) else l for l in i.get("labels", [])}
        if etiquetas & set(ETIQ_FRENO):
            continue
        res.append(i)
    return sorted(res, key=lambda i: i["number"])


def listar_issues() -> tuple[list[dict] | None, str]:
    datos, err = gh_api(f"repos/{DUENO_REPO}/issues?state=open&per_page=100")
    if datos is None:
        return None, err
    if not datos:
        control, err2 = gh_api(f"repos/{DUENO_REPO}/issues?state=all&per_page=1")
        if not control:
            return None, "listado vacío y el control (state=all) también: no comprobado" + (f" ({err2})" if err2 else "")
    return datos, ""


def ramas_loop(cwd: Path | None = None) -> list[tuple[int, str, str]]:
    """(N, rama, sha) de las ramas loop/N del remoto."""
    r = git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin/loop/", cwd=cwd)
    res = []
    for linea in r.stdout.splitlines():
        nombre, sha = linea.split()
        m = re.fullmatch(r"origin/loop/(\d+)", nombre)
        if m:
            res.append((int(m.group(1)), nombre[len("origin/"):], sha))
    return sorted(res)


def reclamo_de(sha_rama: str, cwd: Path | None = None) -> tuple[str, dt.datetime | None]:
    """La sesión y la hora del reclamo de una rama: el commit «loop N: reclamo» más reciente fuera de dev."""
    r = git("log", "--format=%H%x00%cI%x00%B%x01", f"origin/{INTEGRACION}..{sha_rama}", cwd=cwd)
    sesion, hora = "", None
    for bloque in r.stdout.split("\x01"):
        partes = bloque.strip().split("\x00")
        if len(partes) < 3:
            continue
        cuando = dt.datetime.fromisoformat(partes[1].replace("Z", "+00:00"))
        if hora is None or cuando > hora:
            hora = cuando
        m = re.search(r"^Sesión: (\S+)", partes[2], re.M)
        if m and not sesion:
            sesion = m.group(1)
    return sesion, hora


def clasificar_ramas(a, cwd: Path | None = None) -> dict:
    """Las ramas loop/N sin fusionar: propias, ajenas vigentes y varadas (ajenas vencidas)."""
    yo = sesion_actual()
    res = {"propias": [], "vigentes": [], "varadas": []}
    for n, rama, sha in ramas_loop(cwd):
        if es_ancestro(sha, f"origin/{INTEGRACION}", cwd):
            continue
        sesion, hora = reclamo_de(sha, cwd)
        if yo and sesion == yo:
            res["propias"].append(rama)
        elif hora and (ahora(a) - hora).total_seconds() < VENCE_H * 3600:
            res["vigentes"].append(f"{rama} ({sesion or 'sin sesión'}, desde {hora:%Y-%m-%d %H:%M}Z)")
        else:
            res["varadas"].append(rama)
    return res


def leer_veredictos(cwd: Path | None = None) -> dict:
    """{rama: {"sha", "veredicto", "motivo"}} de origin/dev: lo ya juzgado no se reevalúa mientras no cambie su sha."""
    try:
        datos = json.loads(leer_remoto(VEREDICTOS, cwd) or "{}")
    except json.JSONDecodeError:
        return {}
    return datos if isinstance(datos, dict) else {}


def ramas_remotas(cwd: Path | None = None) -> list[tuple[str, str]]:
    r = git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/remotes/origin/", cwd=cwd)
    res = []
    for linea in r.stdout.splitlines():
        partes = linea.split()
        if len(partes) == 2 and partes[0].startswith("origin/") and partes[0] != "origin/HEAD":
            res.append((partes[0][len("origin/"):], partes[1]))
    return res


def clasificar_ajenas(ramas: list[tuple[str, str]], prs: list[dict], veredictos: dict, protegidas: list[str],
                      integradas: set[str]) -> list[str]:
    """El trabajo ajeno al loop sin integrar (paso INTEGRA de LOOP.md §2).

    Cuenta los PR abiertos contra dev desde una rama que no es loop/N, y las ramas que no son del loop, no están en
    dev, no tienen un PR (abierto, cerrado o fusionado) con ese mismo sha ni un veredicto con ese sha.
    `integradas` son los nombres de las ramas cuya punta ya está en dev.
    """
    res = []
    abiertos = set()
    for p in prs:
        cabeza = p.get("head", {}).get("ref", "")
        if p.get("state") == "open" and p.get("base", {}).get("ref") == INTEGRACION and not re.fullmatch(r"loop/\d+", cabeza):
            res.append(f"PR #{p['number']} ({cabeza})")
            abiertos.add(cabeza)
    juzgadas = {(p.get("head", {}).get("ref"), p.get("head", {}).get("sha")) for p in prs}
    for rama, sha in ramas:
        if rama in protegidas or rama.startswith("loop/") or rama in integradas or rama in abiertos:
            continue
        if (rama, sha) in juzgadas:
            continue
        v = veredictos.get(rama)
        if isinstance(v, dict) and v.get("sha") == sha:
            continue
        res.append(f"rama {rama} sin PR")
    return res


def protegidas_lista(cwd: Path | None = None) -> list[str]:
    try:
        return list(json.loads((Path(cwd) if cwd else RAIZ).joinpath(PROTEGIDAS).read_text(encoding="utf-8"))["ramas"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError):
        return [RELEASE, INTEGRACION]


def trabajo_ajeno(cwd: Path | None = None) -> tuple[list[str], str]:
    prs, err = gh_api(f"repos/{DUENO_REPO}/pulls?state=all&per_page=100")
    if prs is None:
        return [], f"PR: no comprobado ({err})"
    ramas = ramas_remotas(cwd)
    integradas = {r for r, sha in ramas if es_ancestro(sha, f"origin/{INTEGRACION}", cwd)}
    return clasificar_ajenas(ramas, prs, leer_veredictos(cwd), protegidas_lista(cwd), integradas), ""


def sesion_actual() -> str:
    return os.environ.get("LOOP_SESION") or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""


def cambios_ajenos_desde(n: int, cwd: Path | None = None) -> bool:
    """¿Llegó a dev algo ajeno al loop después de fusionar la iteración n?

    Se mira solo lo que llegó a dev (`--first-parent`), no los commits de adentro de cada rama: los de una loop/N
    llevan el asunto de su cambio, y contarlos como ajenos no dejaba descansar al loop. Sin encontrar la n, hasta el
    comienzo.
    """
    r = git("log", "--first-parent", "--format=%s", f"origin/{INTEGRACION}", cwd=cwd)
    for asunto in r.stdout.splitlines():
        if not es_del_loop(asunto):
            return True
        if re.search(rf"^(Loop |Merge .*\bloop/){n}\b", asunto):
            return False
    return True


def es_del_loop(asunto: str) -> bool:
    """Un commit del loop: los de sus iteraciones y el merge de una rama loop/N. El merge de otra rama es ajeno."""
    return bool(re.match(r"^(Loop \d+|loop \d+)\b", asunto) or re.match(r"^Merge (pull request #\d+ from \S+/)?(branch ')?loop/\d+\b", asunto))


def calcular_turno(a) -> tuple[str, str, list[str]]:
    avisos = []
    ents = entradas(leer_remoto(BITACORA))
    ramas = clasificar_ramas(a)
    issues, err = listar_issues()
    if issues is None:
        avisos.append(f"issues: no comprobado ({err})")
        issues = []
    ajenos = cambios_ajenos_desde(ents[-2]["n"]) if len(ents) >= 2 else True
    ajenas, err = trabajo_ajeno()
    if err:
        avisos.append(f"trabajo ajeno: {err}")
    modo, motivo = elegir_modo(ents, ramas["propias"] + ramas["varadas"], pedidos_abiertos(issues), ajenos, ajenas,
                               modos_secos())
    return modo, motivo, avisos


def cmd_turno(a) -> int:
    traer()
    modo, motivo, avisos = calcular_turno(a)
    print(f"{modo}: {motivo}")
    for x in avisos:
        print("aviso:", x)
    return OK


def cmd_issues(a) -> int:
    issues, err = listar_issues()
    if issues is None:
        print("issues: no comprobado:", err)
        return ENTORNO
    pedidos = pedidos_abiertos(issues)
    otros = [i for i in issues if "pull_request" not in i and i not in pedidos]
    print(f"pedidos tomables: {len(pedidos)}")
    for i in pedidos:
        print(f"  #{i['number']} {i['title']}")
    for i in otros:
        etiquetas = ",".join(l["name"] for l in i.get("labels", []))
        if i.get("author_association") in CONFIABLES:
            print(f"  frenado #{i['number']} [{etiquetas}] {i['title']}")
        else:
            print(f"  de afuera #{i['number']} (no se abre)")
    return OK


def cmd_contexto(a) -> int:
    traer()
    modo, motivo, avisos = calcular_turno(a)
    print(f"Turno: {modo}: {motivo}")
    ramas = clasificar_ramas(a)
    print("Ramas propias sin fusionar:", ", ".join(ramas["propias"]) or "ninguna")
    print("Reclamos ajenos vigentes:", ", ".join(ramas["vigentes"]) or "ninguno")
    print("Varadas (ajenas vencidas):", ", ".join(ramas["varadas"]) or "ninguna")
    ajenas, err = trabajo_ajeno()
    print("Trabajo ajeno sin integrar:", (", ".join(ajenas) or "ninguno") if not err else err)
    secos = modos_secos()
    print("Modos sin fuente (la deuda no los elige):", "; ".join(f"{m}: {x}" for m, x in secos.items()) or "ninguno")
    prs, err = gh_api(f"repos/{DUENO_REPO}/pulls?state=open&base={INTEGRACION}&per_page=100")
    if prs is None:
        print("PR abiertos contra dev: no comprobado:", err)
    else:
        print("PR abiertos contra dev:", ", ".join(f"#{p['number']} {p['head']['ref']}" for p in prs) or "ninguno")
    ents = entradas(leer_remoto(BITACORA))
    if ents:
        e = ents[-1]
        print(f"Última: Loop {e['n']} · {e['modo']} · {e['fecha']} · rinde {e['campos'].get('Rinde', '?')}")
        sig = next((x["campos"]["Siguiente"] for x in reversed(ents) if x["modo"] == modo and x["campos"].get("Siguiente")), "")
        if sig:
            print("Siguiente de la última de este modo:", sig)
        seguidas = 0
        for x in reversed(ents):
            if x["campos"].get("Revisión", "").startswith("propia"):
                seguidas += 1
            else:
                break
        if seguidas >= 3:
            print(f"Revisión propia en las últimas {seguidas}: si tienes Agent, revisa también esos merges")
    else:
        print("Última: ninguna (primera iteración)")
    for x in avisos:
        print("Aviso:", x)
    faltas = faltas_entorno()
    print("Entorno:", "LISTO" if not faltas else "FALTA " + "; ".join(faltas))
    return OK


# ---------------------------------------------------------------- reclamar

def siguiente_numero(cwd: Path | None = None) -> int:
    ns = [n for n, _, _ in ramas_loop(cwd)] + [e["n"] for e in entradas(leer_remoto(BITACORA, cwd))]
    return max(ns, default=0) + 1


def cmd_reclamar(a) -> int:
    cwd = Path(a.repo) if getattr(a, "repo", None) else None
    yo = sesion_actual()
    if not yo:
        print("reclamar: falta la sesión (CLAUDE_CODE_SESSION_ID o LOOP_SESION)")
        return ENTORNO
    f = traer(cwd)
    if f.returncode != 0:
        print("reclamar: sin remoto:", f.stderr.strip()[:200])
        return SIN_REMOTO
    ramas = clasificar_ramas(a, cwd)
    if ramas["propias"]:
        print(f"Retomar: {ramas['propias'][0]} es de esta sesión")
        return RETOMAR
    for _ in range(3):
        n = siguiente_numero(cwd)
        rama = f"loop/{n}"
        msj = f"loop {n}: reclamo\n\nSesión: {yo}\nModo: {a.modo}\n"
        arbol = git("rev-parse", f"origin/{INTEGRACION}^{{tree}}", cwd=cwd).stdout.strip()
        c = sh("git", "commit-tree", arbol, "-p", f"origin/{INTEGRACION}", "-m", msj, cwd=cwd)
        if c.returncode != 0:
            print("reclamar: no pude crear el commit:", c.stderr.strip())
            return ROJO
        sha = c.stdout.strip()
        p = git("push", "-q", "origin", f"{sha}:refs/heads/{rama}", cwd=cwd)
        if p.returncode == 0:
            git("branch", "-f", rama, sha, cwd=cwd)
            print(rama)
            return OK
        err = p.stderr
        if re.search(r"403|denied|not allowed|permission", err, re.I):
            print("reclamar: sin permiso:", err.strip()[:200])
            return SIN_PERMISO
        if not re.search(r"rejected|already exists|fetch first|stale", err, re.I):
            print("reclamar: sin remoto:", err.strip()[:200])
            return SIN_REMOTO
        traer(cwd)
    print("reclamar: Ocupada (tres choques seguidos)")
    return OCUPADA


# ---------------------------------------------------------------- puerta

CARPETAS_PRUEBA = ("tests",)


def archivos_prueba(raiz: Path | None = None) -> list[str]:
    raiz = raiz or RAIZ
    res = []
    for c in CARPETAS_PRUEBA:
        d = raiz / c
        if d.is_dir():
            res += [str(p.relative_to(raiz)) for p in d.glob("**/test_*.py")]
    return sorted(res)


def paso_loop() -> tuple[str, str]:
    r = sh(sys.executable, "-m", "unittest", "-q", "loop/test_loop.py", timeout=300)
    m = re.search(r"Ran (\d+) test", r.stderr)
    return ("verde" if r.returncode == 0 else "rojo"), (f"{m.group(1) if m else '?'} pruebas" if r.returncode == 0 else r.stderr[-1500:])


def paso_check() -> tuple[str, str]:
    errores = validar()
    return ("verde", "ok") if not errores else ("rojo", "\n".join(errores))


def paso_pruebas(base: dict) -> tuple[str, str]:
    arch = archivos_prueba()
    if not arch:
        if base.get("pruebas", 0) > 0:
            return "rojo", f"no hay pruebas y la base dice {base['pruebas']}"
        return "verde", "0 pruebas (base 0)"
    if not hay_pytest():
        return "entorno", "no hay pytest (python3 loop/loop.py entorno --instalar)"
    r = sh(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *arch, timeout=600)
    m = re.search(r"(\d+) passed", r.stdout)
    n = int(m.group(1)) if m else 0
    if r.returncode != 0:
        fallas = [l for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR", "E "))][:30]
        return "rojo", "\n".join(fallas) or r.stdout[-1500:]
    if n < base.get("pruebas", 0):
        return "rojo", f"{n} pruebas, menos que la base ({base['pruebas']})"
    return "verde", f"{n} pruebas (base {base.get('pruebas', 0)})"


# ---------------------------------------------------------------- el perfil

README = "README.md"
ENLACE_MD = re.compile(r"\]\(([^)\s]+)")
DE_RELLENO = re.compile(r"(?i:agrega aquí|lorem ipsum)|\bTODO\b|\bFIXME\b")  # «Todo» en español no es relleno


class _Etiquetas(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.imgs: list[dict] = []
        self.urls: list[str] = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "img":
            self.imgs.append(d)
            if d.get("src"):
                self.urls.append(d["src"])
        if tag == "a" and d.get("href"):
            self.urls.append(d["href"])

    handle_startendtag = handle_starttag


def es_relativa(url: str) -> bool:
    return not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) and not url.startswith("//")


def revisar_perfil(raiz: Path | None = None) -> list[str]:
    """El README de perfil: toda imagen con alt, las imágenes locales existen, los enlaces son https, mailto o
    relativos y no queda texto de relleno."""
    raiz = raiz or RAIZ
    readme = raiz / README
    if not readme.is_file():
        return [f"{README} no existe"]
    texto = readme.read_text(encoding="utf-8")
    p = _Etiquetas()
    p.feed(texto)
    faltas = []
    for img in p.imgs:
        src = img.get("src") or "(sin src)"
        if not (img.get("alt") or "").strip():
            faltas.append(f"{README}: <img> sin alt: {src[:60]}")
        if img.get("src") and es_relativa(img["src"]) and not (raiz / img["src"].split("#")[0]).exists():
            faltas.append(f"{README}: imagen local que no existe: {img['src']}")
    for url in p.urls + ENLACE_MD.findall(texto):
        if url.startswith("#"):
            continue
        if es_relativa(url):
            if not (raiz / url.split("#")[0]).exists():
                faltas.append(f"{README}: enlace local que no existe: {url}")
            continue
        if not url.startswith(("https://", "mailto:")):
            faltas.append(f"{README}: enlace que no es https ni mailto: {url[:80]}")
    for n, linea in enumerate(texto.splitlines(), 1):
        if DE_RELLENO.search(linea):
            faltas.append(f"{README}:{n}: texto de relleno: {linea.strip()[:60]}")
    return faltas


def paso_perfil() -> tuple[str, str]:
    faltas = revisar_perfil()
    if faltas:
        return "rojo", "\n".join(faltas)
    return "verde", "imágenes con alt y presentes, enlaces https/mailto/locales, sin relleno"


SECRETOS = re.compile(r"(ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9_-]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")


def paso_secretos() -> tuple[str, str]:
    r = git("ls-files")
    hallados = []
    for ruta in r.stdout.splitlines():
        p = RAIZ / ruta
        if not p.is_file() or p.stat().st_size > 2_000_000 or ruta.startswith("loop/test_"):
            continue
        try:
            texto = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if SECRETOS.search(texto):
            hallados.append(ruta)
    return ("verde", "sin secretos") if not hallados else ("rojo", "posibles secretos en: " + ", ".join(hallados))


SENSIBLES = ("loop/loop.py", "loop/puerta_base.json", ".claude/hooks/guardia.py", ".claude/settings.json", "loop/protegidas.json")


def es_prueba(ruta: str) -> bool:
    return bool(re.search(r"(^|/)test_[\w-]*\.py$", ruta))


def paso_frontera() -> tuple[str, str]:
    """Borrar pruebas o tocar la puerta pasa solo con una línea «Frontera: <motivo>» en un commit propio."""
    base = git("merge-base", "HEAD", f"origin/{INTEGRACION}").stdout.strip()
    if not base:
        return "entorno", f"no encuentro la base con origin/{INTEGRACION}"
    diff = git("diff", "--name-status", base).stdout.splitlines()
    sin_commit = git("status", "--porcelain").stdout.splitlines()
    tocados = []
    for linea in diff:
        estado, *rutas = linea.split("\t")
        for ruta in rutas:
            if ruta in SENSIBLES or (estado.startswith("D") and es_prueba(ruta)):
                tocados.append(ruta)
    for linea in sin_commit:
        ruta = linea[3:]
        if ruta in SENSIBLES or (linea[:2].strip() == "D" and es_prueba(ruta)):
            tocados.append(ruta + " (sin commitear)")
    if not tocados:
        return "verde", "nada en la frontera"
    msjs = git("log", "--format=%B", f"{base}..HEAD").stdout
    if re.search(r"^Frontera: \S", msjs, re.M) and not any("sin commitear" in t for t in tocados):
        return "verde", "frontera declarada: " + ", ".join(sorted(set(tocados)))
    return "rojo", "toca la frontera sin «Frontera: <motivo>» en un commit: " + ", ".join(sorted(set(tocados)))


def ruta_sello() -> Path:
    """El sello vive en el directorio git del worktree (no se commitea), resuelto desde RAIZ y no desde el cwd."""
    r = git("rev-parse", "--git-path", "loop-sello")
    return (RAIZ / (r.stdout.strip() or ".git/loop-sello")).resolve()


def cmd_puerta(a) -> int:
    try:
        base = json.loads((RAIZ / BASE_PUERTA).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"puerta: no pude leer {BASE_PUERTA}: {e}")
        return ROJO
    pasos = [("loop", paso_loop), ("check", paso_check), ("pruebas", lambda: paso_pruebas(base)),
             ("perfil", paso_perfil), ("secretos", paso_secretos), ("frontera", paso_frontera)]
    peor = OK
    for nombre, fn in pasos:
        try:
            estado, detalle = fn()
        except Exception as e:  # una puerta que no se pudo evaluar no está aprobada
            estado, detalle = "rojo", f"el paso reventó: {e!r}"
        print(f"{nombre}: {estado}: {detalle.splitlines()[0] if detalle else ''}")
        if estado != "verde":
            for l in detalle.splitlines()[1:40]:
                print("   ", l)
        if estado == "rojo":
            peor = ROJO
        elif estado == "entorno" and peor == OK:
            peor = ENTORNO
    limpio = not git("status", "--porcelain", "--untracked-files=no").stdout.strip()
    if peor == OK:
        if limpio:
            arbol = git("rev-parse", "HEAD^{tree}").stdout.strip()
            ruta_sello().write_text(arbol + "\n", encoding="utf-8")
            print(f"puerta: VERDE (sello {arbol[:12]})")
        else:
            print("puerta: VERDE sin sello (hay cambios sin commitear; commitea y vuelve a correrla para sellar)")
    else:
        print("puerta: " + ("ROJO" if peor == ROJO else "ENTORNO INCOMPLETO (no aprueba)"))
    return peor


# ---------------------------------------------------------------- cierre y fusionada

def cmd_cierre(a) -> int:
    n = a.n
    traer()  # sin esto, en un clon de una sola rama el push de loop/N no deja origin/loop/N y cierre no sale nunca
    faltas = []
    if git("status", "--porcelain").stdout.strip():
        faltas.append("el árbol tiene cambios sin commitear")
    ents = [e for e in entradas((RAIZ / BITACORA).read_text(encoding="utf-8")) if e["n"] == n]
    if not ents:
        faltas.append(f"no hay entrada «## Loop {n} · MODO · AAAA-MM-DD» en {BITACORA}")
    else:
        faltas += faltas_entrada(ents[-1])
    sello = ruta_sello()
    if not sello.exists():
        faltas.append("no hay sello: corre la puerta en verde con el árbol commiteado")
    else:
        arbol = sello.read_text(encoding="utf-8").strip()
        otros = [x for x in git("diff", "--name-only", arbol, "HEAD^{tree}").stdout.splitlines() if x != BITACORA]
        if otros:
            faltas.append("cambió después del sello, además de la bitácora: " + ", ".join(otros))
    cabeza = ref("HEAD")
    remota = ref(f"origin/loop/{n}")
    en_dev = cabeza and es_ancestro(cabeza, f"origin/{INTEGRACION}")
    if not en_dev and remota != cabeza:
        faltas.append(f"loop/{n} no está empujada con este HEAD (git push -u origin HEAD:loop/{n})")
    if faltas:
        for f in faltas:
            print("FALTA", f)
        return ROJO
    print(f"cierre {n}: listo" + (" (ya en dev)" if en_dev else ""))
    return OK


def cmd_fusionada(a) -> int:
    traer()
    for r in (f"origin/loop/{a.n}", f"loop/{a.n}"):
        sha = ref(r)
        if sha:
            if es_ancestro(sha, f"origin/{INTEGRACION}"):
                print(f"fusionada: {r} ({sha[:12]}) está en origin/{INTEGRACION}")
                return OK
            print(f"no fusionada: {r} ({sha[:12]}) no está en origin/{INTEGRACION}")
            return ROJO
    print(f"no encuentro loop/{a.n} ni en el remoto ni local")
    return ROJO


# ---------------------------------------------------------------- check (validador del loop)

def prompt_canonico(texto: str) -> str | None:
    m = re.search(r"## La tarea programada.*?```text\n(.*?)```", texto, re.S)
    return m.group(1) if m else None


def modos_de_loop_md(texto: str) -> dict[str, int]:
    m = re.search(r"## 2\. Modos y turno(.*?)\n## ", texto, re.S)
    res = {}
    if m:
        for fila in re.finditer(r"^\| \*\*([A-Z]+)\*\* \| (\d+) \|", m.group(1), re.M):
            res[fila.group(1)] = int(fila.group(2))
    return res


def validar(raiz: Path = RAIZ) -> list[str]:
    errores = []
    loop_md = (raiz / "LOOP.md").read_text(encoding="utf-8") if (raiz / "LOOP.md").exists() else ""
    skill = raiz / ".claude/skills/iteracion/SKILL.md"
    skill_md = skill.read_text(encoding="utf-8") if skill.exists() else ""
    if not loop_md:
        errores.append("falta LOOP.md")
    if not skill_md:
        errores.append("falta .claude/skills/iteracion/SKILL.md")
    for nombre, texto, tope in (("LOOP.md", loop_md, 28_000), ("SKILL.md", skill_md, 20_000)):
        if len(texto.encode()) > tope:
            errores.append(f"{nombre} pasa de {tope} bytes: ya no cabe en una lectura")
    p = prompt_canonico(loop_md)
    if p is None:
        errores.append("LOOP.md no trae el prompt en «## La tarea programada» (bloque ```text)")
    else:
        if len(p.encode()) > TOPE_PROMPT:
            errores.append(f"el prompt pasa de {TOPE_PROMPT} bytes")
        for pat in PODRIDOS:
            if re.search(pat, p):
                errores.append(f"el prompt trae un hecho que se pudre: /{pat}/")
        if ".claude/skills/iteracion/SKILL.md" not in p:
            errores.append("el prompt no manda leer .claude/skills/iteracion/SKILL.md")
    tabla = modos_de_loop_md(loop_md)
    if tabla != MODOS:
        errores.append(f"la tabla de modos de LOOP.md §2 {tabla} no es la del código {MODOS}")
    # Rutas y órdenes que nombran el protocolo y la skill
    for nombre, texto in (("LOOP.md", loop_md), ("SKILL.md", skill_md)):
        for ruta in set(re.findall(r"`((?:loop|tests|scripts|\.claude|\.github)/[\w./-]+\.\w+)`", texto)):
            if not (raiz / ruta).exists() and not ruta.startswith(("tests/", "scripts/")):
                errores.append(f"{nombre} nombra {ruta}, que no existe")
        for orden in set(re.findall(r"loop/loop\.py (\w+)", texto)):
            if orden not in ORDENES:
                errores.append(f"{nombre} nombra la orden «{orden}», que loop.py no tiene")
    # Permisos y guardia
    try:
        cfg = json.loads((raiz / ".claude/settings.json").read_text(encoding="utf-8"))
        hooks = json.dumps(cfg.get("hooks", {}))
        if "guardia.py" not in hooks:
            errores.append(".claude/settings.json no registra la guardia")
        deny = " ".join(cfg.get("permissions", {}).get("deny", []))
        for d in ("--force", RELEASE, "create_trigger", "update_trigger", "delete_trigger"):
            if d not in deny:
                errores.append(f".claude/settings.json no niega «{d}»")
    except (OSError, json.JSONDecodeError) as e:
        errores.append(f".claude/settings.json ilegible: {e}")
    if not (raiz / ".claude/hooks/guardia.py").exists():
        errores.append("falta .claude/hooks/guardia.py")
    # Skills por paso: si hay skillsf99 a mano, cada skill nombrada en la tabla existe
    sf = os.environ.get("SKILLSF99")
    m = re.search(r"## Skills por paso(.*?)\n## ", skill_md, re.S)
    if m and sf and Path(sf, "skills").is_dir():
        for s in set(re.findall(r"^\| [^|]+ \| `([\w-]+)` \|", m.group(1), re.M)):
            if not Path(sf, "skills", s).is_dir() and not (raiz / ".claude/skills" / s).is_dir():
                errores.append(f"la tabla de skills nombra «{s}», que no está en skillsf99 ni en el repo")
    return errores


def cmd_check(a) -> int:
    errores = validar()
    for e in errores:
        print("ERROR", e)
    if not os.environ.get("SKILLSF99"):
        print("aviso: sin SKILLSF99, la tabla de skills no se comprobó contra el catálogo")
    print("check: ok" if not errores else f"check: {len(errores)} errores")
    return OK if not errores else ROJO


# ---------------------------------------------------------------- entorno

def faltas_entorno() -> list[str]:
    f = []
    if not shutil.which("git"):
        f.append("no hay git")
    if not hay_pytest():
        f.append("no hay pytest (python3 loop/loop.py entorno --instalar)")
    if not ref(f"origin/{INTEGRACION}"):
        f.append(f"no hay origin/{INTEGRACION} (git fetch origin {INTEGRACION})")
    return f


def cmd_entorno(a) -> int:
    if a.instalar and not hay_pytest():
        try:
            r = sh(sys.executable, "-m", "pip", "install", "-q", "pytest", timeout=300)
            print("pip install pytest:", "ok" if r.returncode == 0 else (r.stderr or r.stdout)[-500:])
        except subprocess.TimeoutExpired:
            print("pip install pytest: tiempo agotado")
    if ref(f"origin/{INTEGRACION}"):
        r = git("fetch", "-q", ".", f"refs/remotes/origin/{INTEGRACION}:refs/heads/{INTEGRACION}")
        if r.returncode != 0:
            print(f"aviso: la rama local {INTEGRACION} no se pudo adelantar (tiene commits propios o es la de un worktree); no se tocó")
    faltas = faltas_entorno()
    print("LISTO" if not faltas else "FALTA " + "; ".join(faltas))
    return OK if not faltas else ENTORNO


# ---------------------------------------------------------------- main

ORDENES = {"contexto", "turno", "issues", "reclamar", "puerta", "cierre", "fusionada", "check", "entorno"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="loop.py", description=__doc__)
    ap.add_argument("--ahora", help="fecha fija (ISO, UTC) para lo que depende del reloj")
    sub = ap.add_subparsers(dest="orden", required=True)
    sub.add_parser("contexto", help="el parte de arranque").set_defaults(fn=cmd_contexto)
    sub.add_parser("turno", help="qué modo toca, o REPOSO").set_defaults(fn=cmd_turno)
    sub.add_parser("issues", help="issues abiertos, por confianza y estado").set_defaults(fn=cmd_issues)
    p = sub.add_parser("reclamar", help="numera la iteración y empuja loop/N")
    p.add_argument("--modo", required=True)
    p.add_argument("--repo", help=argparse.SUPPRESS)
    p.set_defaults(fn=cmd_reclamar)
    sub.add_parser("puerta", help="la puerta: un comando, un código; deja el sello").set_defaults(fn=cmd_puerta)
    p = sub.add_parser("cierre", help="¿la iteración N está lista para fusionar?")
    p.add_argument("n", type=int)
    p.set_defaults(fn=cmd_cierre)
    p = sub.add_parser("fusionada", help="¿loop/N ya está en dev?")
    p.add_argument("n", type=int)
    p.set_defaults(fn=cmd_fusionada)
    sub.add_parser("check", help="el validador del loop").set_defaults(fn=cmd_check)
    p = sub.add_parser("entorno", help="LISTO o qué falta (--instalar instala pytest)")
    p.add_argument("--instalar", action="store_true")
    p.set_defaults(fn=cmd_entorno)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

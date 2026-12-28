# bfigueroa99: notas para el agente

El README de perfil de GitHub de Benjamin (`README.md`, con `banner.jpg`). Todo va en español.

- **Ramas**: `dev` es la de integración; `master` es el release, lo que GitHub muestra en el perfil, y solo lo
  promueve el dueño. Nadie empuja a `master`, y a `dev` se llega por PR fusionado con commit de merge.
- **Insignias**: viven en `insignias/`, no se piden a shields.io cada vez que alguien abre el perfil. Una nueva se baja de
  `https://img.shields.io/badge/<nombre>-<color>?style=flat-square&logo=<logo>` y se guarda ahí, en ese mismo estilo.
  Si el color de la marca no deja leer el texto (menos de 4,5 a 1), se oscurece el fondo; Docker, Git, Node.js, uv, Vite,
  Claude Code y FastAPI van así, y no se vuelven a bajar con el color original.
- **Fichas**: `proyectos/` guarda una por proyecto sin código público, enlazada desde el README. Dice solo lo que el
  portafolio ya publica o qué hace y con qué está hecho, y su primera línea nombra la fuente: si cambia, se corrige la ficha.
  Un proyecto de código privado que hoy no está en el README no se agrega sin un pedido del dueño.
- **Capturas**: `capturas/` guarda copias en WebP, no enlaces a otro repo. La de GraphBranch es un recorte de su
  `docs/captura-3d.png` (solo el grafo, para que en un teléfono se distingan las ramas), con datos ficticios. La de
  Políglota es un recorte de su inicio, con la app levantada sin backend (`npm run dev`) en una ventana de 1000 px. La de R6
  Replay Lab es su página Coach, con los datos inventados de `manage.py seed_demo` en una ventana de 720 px. La del
  portafolio es su build en una ventana de 1200 × 750 px, reducida a 960 × 600, con el reloj fijo a las
  13:00 y `help` en la terminal.
- **El loop**: `LOOP.md` (protocolo, directiva y lo que no se toca) y `.claude/skills/iteracion/SKILL.md`
  (`/iteracion`). Su herramienta es `loop/loop.py`; la bitácora, `loop/BITACORA.md` (se lee por la cola).
- **Puerta**: `python3 loop/loop.py puerta`, antes de cada PR. Un comando, un código: 0 verde. Revisa el README
  (imágenes con `alt`, enlaces), las pruebas de `tests/` y la propia herramienta.
- **Sin el loop**: `python3 scripts/verificar_perfil.py` revisa el README y las fichas (imágenes con `alt` y presentes,
  enlaces `https`/`mailto`/locales, anclas, que ninguna ficha quede suelta), el contraste de las insignias y los workflows (cron, acciones fijadas
  por SHA, `permissions:`). Sus pruebas están en `tests/` (`python3 -m pytest -q tests`); solo usa la biblioteca estándar.

<!-- skillsf99:enlace -->
## Skills y herramientas: skillsf99 y supermcp

Las skills de este repo salen de [skillsf99](https://github.com/bfigueroa99/skillsf99) y sus herramientas de
[supermcp](https://github.com/bfigueroa99/supermcp), los dos de la cuenta. Los comandos están en `ENLACE.md` de
skillsf99. Esto es para el agente que trabaja en el repo: las reglas de este archivo sobre ramas, puerta y
vendorizado siguen mandando, y lo que el proyecto construye (sus propios conectores, servidores MCP o skills para
quien lo usa) sigue sus reglas.

- **Buscar y elegir** una skill, también para un paso del loop: `elegir-skills` de skillsf99, y el modelo y el
  esfuerzo de cada paso con `elegir-modelo`. skillsf99 va primero; buscar afuera (`find-skills`, skills.sh) es solo
  para lo que su catálogo no tiene, y lo que sirva se anota para que entre a skillsf99.
- **Rotar**: cada iteración del loop suma, a las skills fijas de su tabla, una de turno: la que hace más que este repo
  no usa. La nombra `python3 "$SKILLSF99/loop/loop.py" rotar .` (`SKILLSF99` es el clon, en `dev`), con lo que hay que
  mirar y su ruta. Se lee entera, se usa en el trabajo y queda en el cuerpo de un commit de la iteración como
  `Skill-de-turno: <nombre>`. Si no se puede correr, sigue con la tabla y dilo.
- **Guardar** una skill nueva o mejorada: la que sirve a otros proyectos va a skillsf99 (PR a su `dev`, o un issue
  allí si esta sesión no puede) y vuelve aquí con `elegir.py copiar`; la que es solo de este repo vive en su carpeta
  de skills y skillsf99 la guarda en `propias/`. Nunca una instalación global ni `npx skills update`.
- **Herramientas**: un servidor MCP, una API o un programa de terminal se conecta como conector de supermcp, con
  versión fija y su aprobación, no suelto en este repo (`.mcp.json`) ni con la clave en el repo.
- **Sin los repos a mano**: en Claude Code en la nube, adjunta `bfigueroa99/skillsf99` (y `bfigueroa99/supermcp`
  si hace falta) con `add_repo`, de solo lectura. Si no se puede, sigue con lo que hay y dilo.
<!-- /skillsf99:enlace -->

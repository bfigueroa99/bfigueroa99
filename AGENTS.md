# bfigueroa99: notas para el agente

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
- **Guardar** una skill nueva o mejorada: la que sirve a otros proyectos va a skillsf99 (PR a su `dev`, o un issue
  allí si esta sesión no puede) y vuelve aquí con `elegir.py copiar`; la que es solo de este repo vive en su carpeta
  de skills y skillsf99 la guarda en `propias/`. Nunca una instalación global ni `npx skills update`.
- **Herramientas**: un servidor MCP, una API o un programa de terminal se conecta como conector de supermcp, con
  versión fija y su aprobación, no suelto en este repo (`.mcp.json`) ni con la clave en el repo.
- **Sin los repos a mano**: en Claude Code en la nube, adjunta `bfigueroa99/skillsf99` (y `bfigueroa99/supermcp`
  si hace falta) con `add_repo`, de solo lectura. Si no se puede, sigue con lo que hay y dilo.
<!-- /skillsf99:enlace -->

## Antes de hacer commit

```sh
python3 scripts/verificar_perfil.py   # README (alt, imágenes, enlaces) y workflows (cron, SHA, permisos)
python3 -m pytest -q tests            # o: python3 -m unittest discover tests
```

Solo usan la biblioteca estándar de Python; no hay nada que instalar.

## snake.yml: estado y decisión pendiente

- Genera `snake.svg` y lo empuja a la rama `output`. Corre por horario (00:00 y 12:00 UTC), a mano y con cada
  push a `master`; no corre en otras ramas.
- Al 2026-12-11 GitHub lo tiene **deshabilitado por inactividad**, la rama `output` no existe y el README no
  muestra la serpiente (se quitó en 2023, commit `ded186b`).
- Decisión del dueño: o se habilita de nuevo (Actions → Generate snake animation → Enable) y se agrega la imagen
  al README, o se borra el workflow. Mientras no se decida, déjalo como está.
- Si se toca: acciones fijadas por SHA con la versión en un comentario, `permissions` mínimos y un cron que no
  corra cada minuto. `verificar_perfil.py` lo comprueba.

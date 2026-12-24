# Lecciones del loop de bfigueroa99

`L-n · visto k · disparador → regla · evidencia`. Una lección vista dos veces se promueve a una prueba o a una
guarda de `loop/loop.py`, y su línea lo dice («ya es guarda» o «ya es prueba»): hasta entonces es la fuente de META.

L-1 · visto 1 · el loop nació sin dueño a la vista (lo creó la rotación de turnos-loops) → la directiva, lo
intocable y la puerta son provisionales hasta que el dueño responda el issue `loop:necesita-humano` de su
creación · creación del loop, 2026-12-14 · el dueño las confirmó el 2026-12-17 (#6) y pidió borrar `snake.yml`

L-2 · visto 1 · una sesión anterior dejó `scripts/verificar_perfil.py` y el arreglo de `snake.yml` en una rama sin
PR (`claude/loop5-2026-12-11`) → antes de hacer algo, mirar si una rama del remoto ya lo trae y rescatarla
(LOOP.md §2) · creación del loop, 2026-12-14 · ya es guarda: `turno` ve las ramas ajenas sin integrar (INTEGRA,
`trabajo_ajeno`), mejora fuera del loop, 2026-12-21

L-3 · visto 1 · `snake.yml` en `master` falla la revisión de workflows de esa rama (cron cada minuto, acciones sin
SHA) → la puerta del loop nace sin esa revisión, para que su línea base en `master` sea verde, y la suma la
iteración que rescata la rama · creación del loop, 2026-12-14

L-4 · visto 1 · AUTOMATIZACION se quedó sin sobre qué trabajar (el dueño pidió borrar `snake.yml`, el único
workflow, #6) y META no tenía una lección vista dos veces, pero la deuda los habría elegido igual, en un loop que
recibe un turno cada varias semanas → la deuda salta los modos sin fuente en `dev` · ya es guarda (`modos_secos`) ·
mejora fuera del loop, 2026-12-21

L-5 · visto 1 · `gh api` a otro repo de la cuenta respondió 403 «not enabled for this session» (2026-12-21): la
sesión solo ve los repos adjuntos → PROYECTOS adjunta el repo con `add_repo` antes de dar un dato por no comprobado
(SKILL.md §3) · mejora fuera del loop, 2026-12-21

L-6 · visto 1 · el clon de la sesión (`git clone --depth 1`, 2026-12-21) tiene `remote.origin.fetch` solo para
`master`: `git fetch origin dev` no crea `origin/dev` y `git fetch origin` no ve las `loop/N`, así que `reclamar` no
podía armar su commit o volvía a tomar un número ocupado → el prompt, la skill y `loop.py` (`traer`) bajan todo con
`+refs/heads/*:refs/remotes/origin/*` · ya es prueba (`test_un_clon_de_una_sola_rama_ve_las_ramas_del_loop`) · mejora
fuera del loop, 2026-12-21

L-7 · visto 2 · una nota en `<sub>` parecía escribirse encima de sí misma en el teléfono, y el loop 27 quiso arreglar lo
mismo en las tecnologías de cada proyecto: era la página de prueba, sin `<!DOCTYPE html>`, que Chrome abre en modo
antiguo; con él, como en GitHub, nada se monta → la página para mirar el perfil con `github-markdown-css` lleva
`<!DOCTYPE html>` (`document.compatMode` dice `CSS1Compat`) antes de dar por cierto un defecto visual · no se vuelve
prueba: esa página no vive en el repo · loops 7 y 27, 2026-12-24

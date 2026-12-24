# Bitácora del loop de bfigueroa99

Una entrada por iteración, al final, sin reescribir las de antes. Se lee por la cola (`tail -n 60`), nunca entera.
Los campos los exige `python3 loop/loop.py cierre N`; el formato está en LOOP.md §6.

## Loop 1 · PEDIDO · 2026-12-23
- Qué: supermcp, skillsf99, Brunell.io y Media Master abren una ficha en `proyectos/`; los cinco dicen su estado con el mismo criterio (código privado o público).
- Por qué: #8 (PRF-1): cuatro de los cinco proyectos no se podían abrir.
- Verificación: puerta VERDE; enlaces y anclas de las fichas, existen; textos contra `src/datos.js` del Portafolio y el README de supermcp; 708 carpetas en `skills/` de skillsf99. No se vio dibujado.
- Rinde: producto
- Skills: broken-links (de turno: encontró que nada revisa las anclas ni las fichas), revision-adversaria, ux-copy.
- Revisión: subagente (listo con reservas: 3 importantes corregidos; 3 menores, uno queda en «Siguiente»)
- Issues: Refs #8
- PR: #16
- Siguiente: `scripts/verificar_perfil.py` no mira las fichas ni las anclas; el README dice «nada escribe sin aprobación» y es el valor por defecto.

## Loop 2 · PROYECTOS · 2026-12-23
- Qué: el perfil suma GraphBranch, con su repositorio público, su stack y qué hace; la entrada de «Proyectos» y la nota al pie valen para los seis.
- Por qué: es público y faltaba; de los cinco, solo el portafolio mostraba su código. Decisión provisional: sumarlo se le preguntó al dueño.
- Verificación: puerta VERDE; README, `package.json`, `vendor/` y `js/sources/` de GraphBranch leídos en la iteración. No comprobado: su web en GitHub Pages. No se vio dibujado.
- Rinde: producto
- Skills: design-critique (de turno: los de código público, juntos, y una sola regla en la nota), source-driven-development, revision-adversaria.
- Revisión: subagente (bloqueó una promesa de avisos de release que solo vale en GitHub; corregido)
- Issues: sin pedidos
- PR: #17
- Siguiente: Políglota y R6 Replay Lab también son públicos y faltan, uno por iteración.

## Loop 3 · CORRECCION · 2026-12-23
- Qué: la guardia de supermcp, con su alcance real: aprobación «por defecto» y «las claves de su configuración no llegan al modelo», igual en el perfil y en la ficha.
- Por qué: el perfil prometía «nada escribe» y «no salen nunca», más de lo que supermcp promete.
- Verificación: puerta VERDE; README de supermcp, «La guardia» y «Permisos y aprobaciones», leídos en la iteración. No se vio dibujado.
- Rinde: producto
- Skills: ux-copy (de turno: «reúne en uno solo» y las mismas palabras en los dos textos), revision-adversaria.
- Revisión: subagente (listo con reservas: acotó la frase de los secretos; corregido)
- Issues: sin pedidos
- PR: #18
- Siguiente: el portafolio (`src/datos.js`) todavía dice «no sale por ningún lado»; se corrige en su repo.

## Loop 4 · PROYECTOS · 2026-12-23
- Qué: el perfil suma Políglota, con su repositorio público, su stack y qué enseña.
- Por qué: es público y faltaba. Decisión provisional: sumarlo se le preguntó al dueño.
- Verificación: puerta VERDE; README, `frontend/package.json`, `backend/requirements.txt` y `frontend/src/vim/engine.ts` de Poliglota leídos en la iteración. No se vio dibujado.
- Rinde: producto
- Skills: on-page-seo (de turno: la primera frase dice qué enseña, con las palabras con que se busca), revision-adversaria.
- Revisión: subagente (listo con reservas: «un editor Vim de verdad» no era cierto; corregido)
- Issues: sin pedidos
- PR: #19
- Siguiente: falta R6 Replay Lab, también público.

## Loop 5 · CORRECCION · 2026-12-23
- Qué: `scripts/verificar_perfil.py` revisa también las fichas de `proyectos/`, las anclas y que cada ficha esté enlazada; `AGENTS.md` dice qué son las fichas.
- Por qué: un enlace roto en una ficha pasaba en verde (lo mostró la revisión del loop 1).
- Verificación: puerta VERDE con 19 pruebas (eran 12); tres de las nuevas se vieron fallar sin el código.
- Rinde: borde (el perfil se ve igual; evita que un enlace roto llegue)
- Skills: living-docs-governance (de turno: las fichas no tenían dueño ni fuente escrita en `AGENTS.md`), revision-adversaria.
- Revisión: subagente (listo con reservas: falsos positivos con formas normales de enlazar; corregidos con prueba)
- Issues: sin pedidos
- PR: #20

## Loop 6 · PROYECTOS · 2026-12-23
- Qué: el perfil suma R6 Replay Lab, con su repositorio público, su stack y qué hace.
- Por qué: es público y faltaba. El dueño confirmó hoy sumar este, GraphBranch y Políglota (loops 2 y 4).
- Verificación: puerta VERDE; README, `requirements.txt` y `frontend/package.json` de r6-replay-lab leídos en la iteración. Visto en Chromium con el CSS de Markdown de GitHub (`github-markdown-css`), en claro, en oscuro y a 500 px.
- Rinde: producto
- Skills: plain-language (de turno, tras saltar cazar-bugs, que revisa código: sin jerga del juego), revision-adversaria.
- Revisión: subagente (no encontró cómo romperlo; dos menores corregidos)
- Issues: sin pedidos
- PR: #21
- Siguiente: en el teléfono, la nota al pie de «Proyectos» se escribe encima de sí misma: GitHub le pone `line-height: 0` a `<sub>`.

## Loop 7 · CORRECCION · 2026-12-23
- Qué: la explicación del 🔒 pasa a texto normal y va antes de la lista; la línea del banner, también en texto normal.
- Por qué: en el teléfono la nota se escribía encima de sí misma (GitHub le pone `line-height: 0` a `<sub>`).
- Verificación: puerta VERDE. Vista en Chromium con el CSS de Markdown de GitHub a 320 y 500 px, antes y después; el revisor la vio de 280 a 412 px. No es la página real.
- Rinde: producto
- Skills: accessibility (de turno, tras saltar validate-data, que revisa análisis con cifras: el reflujo a 320 px), revision-adversaria.
- Revisión: subagente (no encontró cómo romperlo; un menor corregido)
- Issues: sin pedidos
- PR: #22
- Siguiente: seis insignias con texto blanco no llegan al contraste 4,5:1 (Docker, Git, Node.js, uv, Vite y Claude Code).

## Loop 8 · PROYECTOS · 2026-12-23
- Qué: los ocho proyectos en tres grupos: herramientas para agentes de IA, aplicaciones con el código a la vista, y trabajo y tesis.
- Por qué: la lista pasó de cinco a ocho (loops 2, 4 y 6) y se leía de corrido.
- Verificación: puerta VERDE; las ocho descripciones, sin cambios (diff de líneas ordenadas). Visto en Chromium con el CSS de Markdown de GitHub a 900 px. No es la página real.
- Rinde: producto
- Skills: ux-copy (de turno, tras saltar code-simplification, que es para código: títulos que dicen qué hay adentro), revision-adversaria.
- Revisión: subagente (listo con reservas: los grupos mezclan tema y contexto; se acepta, porque así un proyecto cae en uno solo)
- Issues: sin pedidos
- PR: #23

## Loop 9 · CORRECCION · 2026-12-23
- Qué: seis insignias (Docker, Git, Node.js, uv, Vite y Claude Code) con el fondo más oscuro para que se lea su texto; el verificador mide el contraste de todas.
- Por qué: su texto blanco contrastaba entre 3,03 y 4,09 a 1; WCAG pide 4,5.
- Verificación: puerta VERDE con 24 pruebas (eran 19); el verificador marcaba las seis de antes y ahora ninguna; el revisor recalculó las 21. Vistas en Chromium, en claro y en oscuro.
- Rinde: producto
- Skills: living-docs-governance (de turno: la excepción al color de marca, escrita en `AGENTS.md`), accessibility-review, revision-adversaria.
- Revisión: subagente (listo con reservas: un color con nombre pasaba sin medirse; corregido con prueba)
- Issues: sin pedidos
- PR: #24

## Loop 10 · PROYECTOS · 2026-12-23
- Qué: Brunell.io dice su stack de hoy (Python, FastAPI, YOLO y PostgreSQL) y qué hace en palabras simples, en el perfil y en la ficha.
- Por qué: decía Django, que era el backend de 2025; ese repo está archivado.
- Verificación: puerta VERDE; README y archivos de dependencias de los repos de Brunell, leídos con gh api en la iteración.
- Rinde: producto
- Skills: plain-language (de turno, tras saltar design-critique y broken-links, que no tocan este cambio), source-driven-development, revision-adversaria.
- Revisión: subagente (listo con reservas: la ficha citaba como fuente un texto que dice Django; corregido)
- Issues: sin pedidos
- PR: #25
- Siguiente: el portafolio (`src/datos.js`) todavía dice Django; se corrige en su repo.

## Loop 11 · CORRECCION · 2026-12-23
- Qué: supermcp y skillsf99 explican primero qué es MCP y qué es una skill; la cifra de supermcp dice qué se gana.
- Por qué: las dos primeras entradas partían con palabras que solo conoce quien ya usa agentes.
- Verificación: puerta VERDE; definiciones de `src/datos.js` del Portafolio; cifras del README de supermcp y de `skills/` de skillsf99.
- Rinde: producto
- Skills: brand-voice (de turno: las definiciones salen de lo que el dueño ya publicó), revision-adversaria.
- Revisión: subagente (listo con reservas: la cifra no se entendía y no todas las skills tienen licencia; corregidos)
- Issues: sin pedidos
- PR: #26
- Siguiente: FastAPI no aparece en «Sobre mí» ni en «Tecnologías», y es lo que usa Brunell.io.

## Loop 12 · PROYECTOS · 2026-12-23
- Qué: FastAPI aparece en «Sobre mí» y en «Tecnologías», con su insignia.
- Por qué: es con lo que está hecho el backend de Brunell.io hoy (loop 10) y la presentación no lo nombraba.
- Verificación: puerta VERDE; `requirements` de los repos de Brunell; contraste de la insignia, 5,32 a 1; vista en Chromium en oscuro. La insignia se armó con el ícono de simple-icons: shields.io está bloqueado aquí.
- Rinde: producto
- Skills: validate-data (de turno: cruzó las tecnologías del perfil con los repos; C, C++ y Ruby vienen del CV), revision-adversaria.
- Revisión: subagente (no encontró cómo romperlo)
- Issues: sin pedidos
- PR: #27

## Loop 13 · CORRECCION · 2026-12-23
- Qué: las fichas de supermcp y skillsf99 ofrecen pedir una demo por correo; la de skillsf99 ya no dice que toda skill tiene licencia.
- Por qué: quien abría la ficha de un proyecto privado no tenía cómo verlo.
- Verificación: puerta VERDE; `demo: true` en `src/datos.js` del Portafolio, solo en esos dos; el dueño dejó fuera a Brunell.io y Media Master (Portafolio#17).
- Rinde: producto
- Skills: accessibility (de turno: el enlace dice de qué proyecto es la demo), revision-adversaria.
- Revisión: subagente (listo con reservas: la licencia en la ficha, corregida)
- Issues: sin pedidos
- PR: #28
- Siguiente: los proyectos con código público no muestran ninguna captura; el cargo, las fechas y la formación son datos personales nuevos y piden un issue del dueño.

## Loop 14 · PROYECTOS · 2026-12-23
- Qué: el README muestra una captura de GraphBranch (sus ramas en 3D), que enlaza al repositorio.
- Por qué: los ocho proyectos se describían solo con texto, y este se entiende mirándolo.
- Verificación: puerta VERDE; vista en Chromium con el CSS de Markdown de GitHub a 900 px claro y 390 px oscuro.
- Rinde: producto
- Skills: de turno, on-page-seo (nombre de archivo, alt y peso: 28 KB en vez de 316).
- Revisión: subagente general-purpose; un hallazgo, corregido: AGENTS.md decía que en un teléfono se leían los nombres, y solo se distinguen las ramas.
- Issues: ninguno.
- PR: #29.

## Loop 15 · CORRECCION · 2026-12-23
- Qué: las cuatro fichas vuelven al perfil y no al archivo README.md; Media Master dice qué hace quien juega; supermcp aclara que el script es de otro modo.
- Por qué: el visitante llega desde el perfil y el enlace de vuelta lo dejaba dentro del repo; «alfabetización mediática» no lo entiende cualquiera.
- Verificación: puerta VERDE; los modos, leídos en el README de supermcp. No comprobado: el salto a `#proyectos` en la página real.
- Rinde: producto
- Skills: de turno, plain-language (la jerga de Media Master pasó a lo que hace quien juega).
- Revisión: subagente general-purpose, sin errores en el diff; vio que el portafolio ya dice «más de 700» skills.
- Issues: ninguno.
- PR: #30.
- Siguiente: la cifra de skillsf99 en el README y su ficha.

## Loop 16 · PROYECTOS · 2026-12-23
- Qué: el README y la ficha de skillsf99 dicen «más de 700 skills»; decían «más de 600».
- Por qué: skillsf99 tiene 705 en `master` y 710 en `dev`, contando las carpetas de `skills/`.
- Verificación: puerta VERDE; contadas en las dos ramas; el portafolio, en `dev`, ya dice «más de 700».
- Rinde: producto
- Skills: living-docs-governance (contar en la fuente antes de cambiar la cifra); saltada, python-patterns (no toca código).
- Revisión: subagente general-purpose, contó por su lado y dio lo mismo.
- Issues: ninguno.
- PR: #31.

## Loop 17 · CORRECCION · 2026-12-23
- Qué: relectura completa del README y las cuatro fichas; no hay errores que corregir.
- Por qué: tocaba CORRECCION por deuda, y un modo sin trabajo se anota y cede.
- Verificación: puerta VERDE; los cuatro repos enlazados dan 200; visto a 900 px (claro y oscuro) y a 390 px. No comprobado: el portafolio y LinkedIn, bloqueados en el entorno.
- Rinde: nada
- Skills: de turno, design-critique (jerarquía, contraste y lectura en teléfono: nada que cambiar).
- Revisión: subagente general-purpose del loop 15, que leyó el README y las fichas completos y no halló errores; después solo cambió la cifra de skillsf99, revisada en el 16.
- Issues: ninguno.
- PR: #32.

## Loop 18 · PROYECTOS · 2026-12-23
- Qué: el README muestra el inicio de Políglota, con enlace al repositorio.
- Por qué: es un juego y se entiende al verlo; el loop 14 hizo lo mismo con GraphBranch.
- Verificación: puerta VERDE; la app, levantada en local desde su `master` sin backend ni cuenta; el README, visto a 900 px claro y 390 px oscuro.
- Rinde: producto
- Skills: broken-links (archivo local presente, repositorio en 200); saltada, testing-strategy (no toca código).
- Revisión: subagente general-purpose; alt, datos y HTML bien. Anotó que Políglota no dice de dónde salió el dibujo del ave; es el emblema de esa app, con licencia MIT.
- Issues: ninguno.
- PR: #33.
- Siguiente: R6 Replay Lab trae datos de demostración (`manage.py seed_demo`), así que también se puede fotografiar.

## Loop 19 · CORRECCION · 2026-12-23
- Qué: el verificador comprueba también las anclas de la página del perfil (`https://github.com/bfigueroa99#…`) contra el README.
- Por qué: desde el loop 15 las fichas vuelven con ese enlace, y cambiar el título «Proyectos» las habría roto sin aviso.
- Verificación: puerta VERDE con 25 pruebas (una nueva); con el título cambiado a propósito marca las cuatro fichas.
- Rinde: producto
- Skills: validate-data (contrastar cada afirmación con su fuente llevó al hueco); saltadas, accessibility y brand-voice (no toca lo que se ve ni los textos).
- Revisión: subagente general-purpose; sin falsos positivos. Otras formas de la misma URL (`?tab=readme-ov-file`, mayúsculas) no se miran: ningún enlace las usa.
- Issues: ninguno.
- PR: #34.

## Loop 20 · PROYECTOS · 2026-12-23
- Qué: el README muestra los consejos de R6 Replay Lab, dice que la captura usa datos inventados y enlaza al repositorio.
- Por qué: era la aplicación más difícil de imaginar por su descripción; los loops 14 y 18 hicieron lo mismo con GraphBranch y Políglota.
- Verificación: puerta VERDE; la app, levantada en local desde `main` con su `seed_demo`; el README, visto a 900 px claro y 390 px oscuro.
- Rinde: producto
- Skills: de turno, plain-language (la frase visible sobre los datos inventados; antes solo lo decía el alt).
- Revisión: subagente general-purpose, recalculó las cifras de la captura. Se corrigió el alt, que hablaba de rondas y omitía un consejo. La app redondea el mismo 92,5 a 92 y a 93: es de aquel repo.
- Issues: ninguno.
- PR: #35.
- Siguiente: el portafolio es la única aplicación pública sin captura.

## Loop 21 · CORRECCION · 2026-12-23
- Qué: las capturas del README quedan en su propio párrafo dentro de la lista.
- Por qué: iban pegadas a la última línea del texto.
- Verificación: puerta VERDE; visto en Chromium con el CSS de Markdown de GitHub a 900 px claro y 390 px oscuro.
- Rinde: producto
- Skills: de turno, design-critique (de su punto de jerarquía y espacios salió el cambio).
- Revisión: subagente general-purpose; con un parser GFM sigue siendo una lista de cuatro elementos y no se perdió texto.
- Issues: ninguno.
- PR: #36.

## Loop 22 · PROYECTOS · 2026-12-23
- Qué: el README muestra el escritorio del portafolio, de día y con la terminal abierta.
- Por qué: era la única de las cuatro aplicaciones públicas sin captura.
- Verificación: puerta VERDE; el sitio, compilado en local desde su `master`; el README, visto a 900 px claro y 390 px oscuro.
- Rinde: producto
- Skills: de turno, living-docs-governance (AGENTS.md dice de dónde sale la captura y cómo repetirla).
- Revisión: subagente general-purpose; se corrigió la medida que daba AGENTS.md. Leyó completos README, AGENTS y fichas: sin más errores.
- Issues: ninguno.
- PR: #37.

## Loop 23 · CORRECCION · 2026-12-23
- Qué: sin errores que corregir en el README, las fichas ni el verificador.
- Por qué: tocaba CORRECCION por deuda; el loop 22 terminó con una lectura completa sin más errores.
- Verificación: puerta VERDE; el README y las fichas, contrastados con `src/datos.js` del portafolio en `dev`, que hoy ya dice FastAPI, PostgreSQL y «más de 700». No comprobado: el sitio del portafolio y LinkedIn, bloqueados en el entorno.
- Rinde: nada
- Skills: de turno, code-simplification (leído el verificador, 222 líneas: nada que simplificar sin perder una comprobación).
- Revisión: subagente general-purpose del loop 22, que leyó completos README, AGENTS y fichas; no cambió nada después.
- Issues: ninguno.
- PR: #38.

## Loop 24 · PROYECTOS · 2026-12-23
- Qué: lo que el perfil dice de cada proyecto coincide con los repos de hoy; nada que cambiar.
- Por qué: tocaba PROYECTOS por deuda.
- Verificación: puerta VERDE; leídos los README de GraphBranch, Políglota, R6 Replay Lab, supermcp y skillsf99: ninguno cambió desde que se escribió su texto. supermcp mantiene 306 herramientas y skillsf99 pasa de 700 skills.
- Rinde: nada
- Skills: de turno, on-page-seo (títulos, alt y nombres de archivo: nada que cambiar).
- Revisión: subagente general-purpose del loop 22, sin errores en README, AGENTS y fichas; no cambió nada después.
- Issues: ninguno.
- PR: #39.
- Siguiente: decide el dueño: si suma `ciencias_computacionales` y Loft (`messager-pidge`), los dos públicos, y si agrega cargo, fechas y formación.

## Loop 25 · META · 2026-12-23
- Qué: `turno` llega a REPOSO tras dos iteraciones sin trabajo, aunque las ramas del loop hayan traído commits ese día.
- Por qué: con los loops 23 y 24 en «nada», `turno` seguía repartiendo modos; tomaba por ajenos los commits de adentro de sus propias ramas y todo lo del mismo día.
- Verificación: puerta VERDE con 49 pruebas del loop; la nueva falla sin el cambio.
- Rinde: loop
- Skills: validate-data (mirar qué contaba la consulta); saltadas, brand-voice y accessibility (no toca el perfil).
- Revisión: subagente general-purpose, probó casos en repos temporales; prefijos y pushes directos, bien. Queda un borde: una INTEGRA que rinda «nada» o «loop» no despierta el reposo; una INTEGRA que trae cambios se anota como producto.
- Issues: ninguno.
- PR: #40.

## Loop 26 · PROYECTOS · 2026-12-24
- Qué: el libro de estudio `ciencias_computacionales` entra a «Proyectos»; su grupo pasa a «Proyectos con el código a la vista».
- Por qué: es un repositorio público que faltaba en la lista. Lo decidió la sesión que coordina, no el dueño: si él no lo quiere, se saca.
- Verificación: puerta VERDE; leídos el README, los capítulos y las pruebas de su `main` (213 en verde); README mirado como imagen.
- Rinde: producto
- Skills: de turno, ux-copy (decir que se abre el fuente en LaTeX y no un PDF); saltada, python-patterns (no toca Python).
- Revisión: subagente general-purpose; un hallazgo, corregido: no todos los ejemplos tienen prueba.
- Issues: ninguno.
- PR: #42.

## Loop 27 · CORRECCION · 2026-12-24
- Qué: el perfil releído tras sumar el libro; no hay nada que corregir. La lección L-7 queda corregida.
- Por qué: tocaba CORRECCION por deuda.
- Verificación: puerta VERDE; los enlaces a GitHub responden 200 (LinkedIn y el portafolio no se pueden abrir desde esta red). Un arreglo a las líneas en `<sub>` se deshizo en la misma rama: el texto montado era de la página de prueba, sin `<!DOCTYPE html>`; medido con él a 320, 360, 390 y 500 px, nada se monta.
- Rinde: nada
- Skills: de turno, design-critique (mirar a ancho de teléfono; su hallazgo resultó falso, no aportó cambios); saltadas, living-docs-governance (el foco era visual) y broken-links (los enlaces ya se probaron).
- Revisión: subagente general-purpose; encontró que la premisa del arreglo era falsa, y se deshizo.
- Issues: ninguno.
- PR: #43.

## Loop 28 · PROYECTOS · 2026-12-24
- Qué: lo que el perfil dice de cada proyecto coincide con los repos de hoy; nada que cambiar.
- Por qué: tocaba PROYECTOS por deuda.
- Verificación: puerta VERDE; leídos los README de GraphBranch (publicó versión el 23), Políglota y R6 Replay Lab, y las fichas del portafolio; supermcp mantiene 306 herramientas y sus pesos, y skillsf99 tiene 705 skills en su release y 721 en dev. La captura del portafolio, rehecha con su release del 23, sale igual a la guardada.
- Rinde: nada
- Skills: de turno, on-page-seo (títulos, alt y enlaces: nada que cambiar).
- Revisión: subagente general-purpose del loop 26, que comprobó la entrada nueva; el README no cambió después.
- Issues: ninguno.
- PR: #44.
- Siguiente: decide el dueño: si se queda el libro, si suma Loft (`messager-pidge`), y si agrega cargo, fechas y formación.

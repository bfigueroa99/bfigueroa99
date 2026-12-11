# Bitácora del loop

Una entrada por iteración (método skillsf99: seguridad/bugs > pruebas > deuda > docs). Rama de trabajo:
`claude/loop5-2026-12-11`, sin fusionar.

## 2026-12-11 · iteración 1 · cron de snake.yml corría 120 veces al día

- **Qué**: el horario era `* */12 * * *`, que en cron significa *cada minuto* de las horas 0 y 12 (60 + 60
  corridas diarias), no "cada 12 horas" como decía el comentario. Pasa a `0 */12 * * *`: dos corridas al día.
- **Por qué**: bug; gasta minutos de Actions y llena el historial de corridas y de commits en la rama `output`.
- **Cómo se verificó**: lectura del campo de minutos; la prueba de la iteración 4 lo comprueba de forma
  automática. Nota: GitHub tiene el workflow deshabilitado por inactividad (`disabled_inactivity`), así que hoy
  no corre; el arreglo importa si el dueño lo vuelve a habilitar.
- **Skill**: `ci-cd-and-automation` (skillsf99).

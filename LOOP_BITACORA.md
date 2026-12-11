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

## 2026-12-11 · iteración 2 · permisos mínimos, concurrencia y tope de tiempo en snake.yml

- **Qué**: `permissions: {}` a nivel de workflow y `contents: write` solo en el job que empuja a `output`;
  `concurrency` (grupo `snake-output`, sin cancelar) y `timeout-minutes: 10`.
- **Por qué**: seguridad. Sin bloque `permissions`, el `GITHUB_TOKEN` hereda el permiso por defecto del repo,
  que en cuentas antiguas es lectura y escritura en todo (issues, PR, packages…). Con dos disparadores
  (horario + push a master) dos corridas podían empujar a la vez a `output`.
- **Cómo se verificó**: el YAML se carga con `yaml.safe_load`; la prueba de la iteración 4 exige el bloque.
- **Skill**: `security-review` y `ci-cd-and-automation` (skillsf99).

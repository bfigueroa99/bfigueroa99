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

## 2026-12-11 · iteración 3 · acciones al día y fijadas por commit

- **Qué**: `crazy-max/ghaction-github-pages@v2.6.0` → v5.1.0 y `Platane/snk/svg-only@v2` → v3.5.0, las dos
  fijadas por SHA de commit con la versión en un comentario.
- **Por qué**: la v2.6.0 declara `runs.using: node12`, que los runners de GitHub ya no ejecutan: si el dueño
  vuelve a habilitar el workflow, el paso que empuja a `output` falla. snk v2 usa node16 (obsoleto). Fijar por
  SHA evita que alguien mueva una etiqueta y cambie el código que corre con permiso de escritura.
- **Cómo se verificó**: se leyó el `action.yml` de cada etiqueta con `git fetch --depth 1` (solo lectura):
  v2.6.0 → node12, v5 → node24; snk v2 → node16, v3 → node24. Las entradas que usa este workflow
  (`github_user_name`, `outputs`, `target_branch`, `build_dir`, env `GITHUB_TOKEN`) siguen iguales en ambas.
  No se corrió el workflow (no corre en esta rama ni se dispara a mano).
- **Riesgo**: cambio de versión mayor; en v5 `allow_empty_commit` pasó a `false` por defecto (no afecta aquí,
  `keep_history` no se usa). Conviene una corrida manual (`workflow_dispatch`) tras fusionar.

## 2026-12-11 · iteración 4 · verificación del perfil con pruebas

- **Qué**: `scripts/verificar_perfil.py` (solo biblioteca estándar) revisa que toda `<img>` del README tenga
  `alt`, que las imágenes locales existan, que los enlaces sean https/mailto/relativos, y en los workflows que
  ningún cron corra cada minuto, que las acciones estén fijadas por SHA y que haya `permissions:` en la raíz.
  `tests/test_verificar_perfil.py` lo prueba con casos buenos y malos y exige que este repo pase.
- **Por qué**: deja como prueba lo arreglado en las iteraciones 1–3, para que no vuelva.
- **Cómo se verificó**: `python3 -m pytest -q tests` → 9 passed; `python3 scripts/verificar_perfil.py` → ok;
  contra el `snake.yml` original (6d8cc3e) marca los 4 problemas. `ruff check scripts tests` → sin hallazgos.
- **Skill**: `test-driven-development` (skillsf99).

## 2026-12-11 · iteración 5 · AGENTS.md: cómo verificar y estado de snake.yml

- **Qué**: AGENTS.md dice cómo correr la verificación y las pruebas, y documenta el estado real de `snake.yml`
  (deshabilitado por inactividad, sin rama `output`, la serpiente no sale en el README desde `ded186b`) con la
  decisión que queda al dueño: habilitarlo y mostrarlo, o borrarlo.
- **Por qué**: el workflow parecía vivo y no lo está; un agente futuro podía "arreglarlo" o borrarlo sin saber.
- **Cómo se verificó**: estado leído con `gh api repos/bfigueroa99/bfigueroa99/actions/workflows` (solo
  lectura) y lista de ramas; `python3 scripts/verificar_perfil.py` → ok.
- **Skill**: `documentation` / `code-review-and-quality` (skillsf99).

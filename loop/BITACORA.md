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

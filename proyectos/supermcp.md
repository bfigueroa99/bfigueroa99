<!-- Fuente: la ficha pública del portafolio (src/datos.js) y el README de supermcp. Si cambian, se corrige aquí. -->
# supermcp

Un servidor MCP que conecta a un agente de IA con todo lo demás. 🔒 El código no es público.

## Qué hace

MCP es el protocolo con que un agente de IA usa herramientas de afuera. supermcp junta en un solo servidor las de otros
servidores MCP, APIs, bases de datos, archivos y el navegador. Si uno se cae, los demás siguen.

- **Por defecto, nada escribe sin aprobación.** Leer pasa; escribir o borrar pregunta antes.
- **Una herramienta que cambia después de aprobada queda bloqueada.**
- **Las claves de su configuración no llegan al modelo**, y cada llamada queda en una bitácora.
- **El modelo no recibe el listado entero**: busca la herramienta que necesita. En otro modo puede encadenar varias en un
  script de Python, que corre aislado, sin archivos ni red.

## En cifras

Con 306 herramientas de 16 servidores, la lista completa pesa 287 KB. El modelo recibe 1,7 KB y busca la que necesita, así
que le queda más espacio para la tarea.

## Hecho con

Python, FastMCP, el sandbox Monty y uv.

## Verlo andando

El código es privado, pero te lo puedo mostrar: [pide una demo de supermcp](mailto:bfigueroa@miuandes.cl?subject=Demo%20de%20supermcp).

[Volver a los proyectos](https://github.com/bfigueroa99#proyectos)

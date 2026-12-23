<!-- Fuente: la ficha pública del portafolio (src/datos.js) y, para las cifras, el README de supermcp. Si cambian, se corrige aquí. -->
# supermcp

Un servidor MCP que conecta a un agente de IA con todo lo demás. 🔒 Repositorio privado.

## Qué hace

MCP es el protocolo con que un agente de IA usa herramientas de afuera. supermcp junta en un solo servidor las de otros
servidores MCP, APIs, bases de datos, archivos y el navegador. Si uno se cae, los demás siguen.

- **Nada escribe sin aprobación.** Leer pasa; escribir o borrar pregunta antes.
- **Una herramienta que cambia después de aprobada queda bloqueada** hasta que alguien la vuelve a aprobar.
- **Los secretos no salen**, y cada llamada queda en una bitácora.
- **El modelo no recibe el listado entero**: busca la herramienta que necesita o encadena varias en un script de Python,
  que corre aislado, sin archivos ni red.

## En cifras

Medido con 306 herramientas de 16 servidores:

- El listado que ve el modelo baja de 287 KB a 1,7 KB.
- La búsqueda pone la herramienta correcta entre los cinco primeros resultados en el 91 % de las tareas en inglés y en
  el 94 % de las mismas en español.

## Hecho con

Python, FastMCP, el sandbox Monty y uv.

[Volver a los proyectos](../README.md#proyectos)

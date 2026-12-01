<!-- en-sha: 1e1472ef70 -->
# Perfetto: encontrar fugas de memoria en Android con SQL y agentes de IA

_type: news-summary · created: 2026-12-01 · updated: 2026-12-01 · confidence: high_

`hacker-news` `agentic-systems`

## Resumen

La entrada del blog de Perfetto muestra un flujo en el que un agente de IA analiza un volcado de heap de Android con consultas SQL sobre una traza de Perfetto, detecta que un fragmento destruido sigue retenido por un callback de ActivityResultRegistry (unos 142 MB en cinco instancias) y lo localiza en la llamada a register del código fuente. El diálogo mostrado es un ejemplo ilustrativo del equipo de Perfetto, no un caso medido, y los detalles de la corrección quedaron cortados en el texto legible.

## Puntos clave

- Perfetto muestra a un agente de IA ejecutando SQL sobre un volcado de heap para hallar una fuga: cinco fragmentos destruidos retenidos por un callback de ActivityResultRegistry, unos 142 MB.
- El agente localiza después la llamada a register en el código fuente que mantiene el fragmento accesible.
- El diálogo es un ejemplo ilustrativo del equipo de Perfetto y el texto se cortó antes de la corrección.

## Fuente

[Leer la historia original](https://perfetto.dev/blog/hunting-android-memory-leaks)

## Páginas relacionadas

[Agentic systems](../concepts/agentic-systems.md)

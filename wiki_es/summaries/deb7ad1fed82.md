<!-- en-sha: 700e066fe8 -->
# Show HN: Sophon-Realtime-4B, un modelo de voz abierto full-duplex para una GPU de 24 GB

_type: news-summary · created: 2026-11-29 · updated: 2026-11-29 · confidence: high_

`hacker-news` `compute-buildout`

## Resumen

Adventists AI ha publicado Sophon-Realtime, una familia abierta de modelos de voz full-duplex, y la publicación de HN destaca la versión de 4B para una sola GPU de 24 GB o un Mac de 16 GB. El README describe tres versiones de 32B (Tag, Flash y E2E) que comparten un mismo modelo que escucha la voz, decide cuándo el usuario ha terminado y escribe la respuesta, y que solo difieren en cómo esa respuesta se convierte en sonido; las versiones de 4B conservan los turnos de palabra, las interjecciones, la interrupción y las etiquetas de sonido, pero razonan bastante menos (VoiceBench 62,4 frente a 82,8 en la de 32B; Big Bench Audio 44,3% frente a 81,8%) y no admiten llamadas a herramientas. El código y los pesos son Apache-2.0, una API alojada habla el protocolo OpenAI Realtime con tres horas gratuitas, e instalarlo sin TensorRT es unas tres veces más lento bajo carga (primer audio de unos 2,4 s frente a 0,75 s con 16 usuarios). Las cifras son ejecuciones del propio desarrollador en una H100 y un M4 Max con la memoria limitada a los objetivos de 24 GB y 16 GB, todavía no en tarjetas físicas, y el proyecto indica que el 27 de noviembre cambió su evaluador de Full-Duplex-Bench a la regla oficial de ventana, lo que movió cifras anteriores. La afirmación de liderar los modelos abiertos en turnos de palabra es del propio proveedor.

## Puntos clave

- Sophon-Realtime es una familia abierta de voz full-duplex con licencia Apache-2.0; la versión de 4B apunta a una GPU de 24 GB o un Mac de 16 GB.
- La de 4B conserva turnos de palabra, interjecciones e interrupción, pero puntúa 62,4 en VoiceBench frente a 82,8 de la de 32B y no puede llamar a herramientas.
- Sin TensorRT la voz va unas 3 veces más lenta bajo carga (primer audio de ~2,4 s frente a ~0,75 s con 16 usuarios).
- El desarrollador volvió a puntuar Full-Duplex-Bench el 27 de noviembre con la regla oficial de ventana, lo que cambió cifras anteriores.
- Todos los resultados son propios, en configuraciones H100 y M4 Max con memoria limitada, aún no en tarjetas físicas de 24 GB ni Macs de 16 GB.

## Fuente

[Leer la historia original](https://github.com/adventists-ai/sophon-realtime)

## Páginas relacionadas

[Compute and the data-center build-out](../concepts/compute-buildout.md)

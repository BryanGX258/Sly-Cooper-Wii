# Rendimiento de Wii · Listas GX y geometría compartida

> **Archivo histórico · Cove · Listas GX.** Cove36 identifica la variante que usa listas para lotes compatibles desde 36 índices. El barrido comparable está en [Cut](RENDIMIENTO-GUNBOAT.md).
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

En Dolphin, el recorrido de The Gunboat Graveyard pasó de 39,45 a 42,85 FPS. Sus 220 cuadros medidos excedieron el presupuesto de 16,667 ms. El dibujo del mundo consumió 17,43 ms de media. Había que ahorrar 6,64 ms de trabajo por cuadro, un 28,5 % del coste medido, y reducir los picos.

Se comparó con la [referencia anterior](RENDIMIENTO-GUNBOAT.md). Se mantuvieron las físicas, la lógica de animación, la mezcla a 48 kHz, las texturas, el número y orden de los triángulos, los efectos y la salida NTSC 480i de 640 × 480. El [análisis de PS2 y Wii](ARQUITECTURA-WII.md) identifica las decisiones de diseño, las fuentes técnicas y el código modificado.

## El muelle en movimiento

La prueba reproduce una orden de avance y dos secuencias de doble salto a partir del cuadro 24. Es un tramo inicial desde el túnel hacia el muelle. Como el juego avanza según su reloj, un número fijo de cuadros puede cubrir distancias diferentes. El recorrido no representa todo el nivel.

| Indicador | Antes | Final |
| `---` | `---`: | `---`: |
| FPS medios | 39,45 | 42,85 |
| Trabajo medio, ms | 25,32 | 23,31 |
| Dibujo medio, ms | 19,30 | 17,43 |
| P95 total, ms | 27,68 | 25,26 |
| Peor intervalo, ms | 46,71 | 44,39 |

## Ocho entradas exigentes con 220 intervalos cada una

Todos los tiempos están en milisegundos. Trabajo abarca desde la lectura de entrada hasta antes de presentar el cuadro. Dibujo mide el mundo, antes de la interfaz. El P95 y el pico corresponden al intervalo completo entre lecturas, con presentación incluida. La última columna cuenta los cuadros cuyo trabajo excedió 1/60 s.

| Entrada | FPS antes | FPS finales | Cambio | Trabajo antes | Trabajo final | Dibujo final | P95 final | Pico final | >16,667 ms |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 107 · The Gunboat Graveyard | 39,48 | 43,35 | +9,8 % | 25,30 | 23,04 | 17,35 | 24,59 | 29,17 | 220 |
| 502 · Burning Rubber | 44,70 | 50,90 | +13,9 % | 22,34 | 19,40 | 13,53 | 23,29 | 44,74 | 168 |
| 201 · Muggshot's Turf | 49,29 | 53,97 | +9,5 % | 20,26 | 18,41 | 11,49 | 22,59 | 27,93 | 150 |
| 207 · Back Alley Heist | 49,29 | 54,64 | +10,9 % | 20,26 | 18,27 | 14,54 | 19,07 | 21,16 | 203 |
| 402 · Flaming Temple of Flame | 50,91 | 57,09 | +12,1 % | 19,61 | 17,48 | 13,48 | 18,36 | 18,70 | 197 |
| 108 · The Eye of the Storm | 55,01 | 57,18 | +4,0 % | 18,15 | 17,45 | 13,64 | 18,40 | 21,93 | 193 |
| 404 · The King of the Hill | 56,80 | 58,58 | +3,1 % | 13,54 | 12,86 | 10,83 | 18,15 | 20,22 | 66 |
| 206 · Straight to the Top | 55,98 | 58,98 | +5,3 % | 17,69 | 16,58 | 12,81 | 17,73 | 20,64 | 139 |

Burning Rubber pasó de 59,63 FPS en el barrido corto a 50,90 en la prueba larga. La diferencia muestra por qué una media de entrada no basta para declarar un mapa estable.

## Barrido de 43 entradas

En los 38 intervalos por entrada, el tiempo medio de trabajo se redujo en los 43 mapas. En 38 mapas la media llegó a 59 FPS. De los 1.634 intervalos, 264 excedieron 16,667 ms. En 29 mapas ninguna muestra superó ese límite.

| Indicador comparable | Anterior | Final |
| `---` | `---`: | `---`: |
| Tiempo medio de trabajo, ms | 13,89 | 12,70 |
| Mapas con media de 59 FPS o más | 32 | 38 |
| Mapas con media de 59,9 FPS o más | 31 | 32 |
| Cuadros por encima del umbral histórico de 16 ms | 513 | 362 |

El contador exacto de 1/60 s se introdujo en este ciclo. Se conserva el anterior de 16 ms para comparar con mediciones históricas. Sumando barrido, recorridos largos y muelle, 29 de 43 mapas respetaron 1/60 s en todos sus tramos medidos. Hubo 1820 excesos en 3614 muestras. Los mapas pesados tienen más muestras por las repeticiones.

| Entrada | FPS antes | FPS finales | Cambio | Trabajo antes | Trabajo final | Dibujo final | P95 final | Pico final | >16,667 ms |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 107 · The Gunboat Graveyard | 39,96 | 44,51 | +11,4 % | 25,00 | 22,44 | 17,03 | 23,65 | 24,00 | 38 |
| 207 · Back Alley Heist | 48,96 | 54,12 | +10,5 % | 20,40 | 18,42 | 14,68 | 18,97 | 19,98 | 36 |
| 404 · The King of the Hill | 51,26 | 55,47 | +8,2 % | 19,48 | 18,00 | 15,37 | 18,62 | 19,23 | 38 |
| 201 · Muggshot's Turf | 51,63 | 57,46 | +11,3 % | 19,34 | 17,06 | 13,48 | 18,05 | 21,93 | 26 |
| 402 · Flaming Temple of Flame | 50,13 | 57,71 | +15,1 % | 19,92 | 17,30 | 12,32 | 18,46 | 18,49 | 33 |
| 108 · The Eye of the Storm | 56,97 | 59,07 | +3,7 % | 17,52 | 16,90 | 13,30 | 17,19 | 20,88 | 28 |
| 206 · Straight to the Top | 54,43 | 59,16 | +8,7 % | 18,34 | 16,87 | 13,14 | 17,62 | 18,43 | 30 |
| 502 · Burning Rubber | 50,87 | 59,63 | +17,2 % | 19,63 | 16,73 | 12,92 | 17,99 | 17,99 | 18 |
| 101 · Prowling the Grounds | 59,94 | 59,88 | -0,1 % | 13,08 | 12,33 | 8,89 | 17,08 | 17,30 | 0 |
| 200 · A Rocky Start | 59,94 | 59,88 | -0,1 % | 4,48 | 4,37 | 2,49 | 17,01 | 17,27 | 0 |
| 506 · Sinking Peril | 59,94 | 59,90 | -0,1 % | 15,07 | 13,90 | 9,44 | 17,14 | 17,52 | 0 |
| 100 · A Stealthy Approach | 59,94 | 59,94 | 0,0 % | 7,91 | 7,59 | 4,62 | 16,70 | 16,76 | 0 |
| 400 · A Perilous Ascent | 59,94 | 59,94 | 0,0 % | 7,16 | 6,96 | 3,73 | 16,82 | 17,46 | 0 |
| 308 · A Deadly Dance | 59,94 | 59,94 | 0,0 % | 14,68 | 14,16 | 11,37 | 17,01 | 17,30 | 0 |
| 301 · The Swamp's Dark Center | 59,94 | 59,94 | 0,0 % | 14,82 | 13,94 | 9,86 | 16,68 | 16,68 | 0 |
| 302 · The Lair of the Beast | 59,53 | 59,94 | +0,7 % | 16,57 | 13,77 | 10,81 | 16,69 | 16,92 | 0 |
| 407 · A Desperate Race | 59,94 | 59,94 | 0,0 % | 14,40 | 13,33 | 9,92 | 17,58 | 17,74 | 0 |
| 103 · Into the Machine | 59,94 | 59,94 | 0,0 % | 13,05 | 12,23 | 8,93 | 16,69 | 17,11 | 0 |
| 208 · Last Call | 59,94 | 59,94 | 0,0 % | 12,15 | 11,32 | 8,50 | 16,73 | 16,98 | 0 |
| 305 · Descent into Danger | 59,94 | 59,94 | 0,0 % | 11,92 | 10,92 | 7,99 | 17,11 | 29,18 | 1 |
| 408 · Flame Fu! | 59,94 | 59,94 | 0,0 % | 11,73 | 10,23 | 6,41 | 17,48 | 17,71 | 0 |
| 204 · At the Dog Track | 56,80 | 59,94 | +5,5 % | 17,57 | 16,44 | 13,84 | 16,93 | 17,00 | 12 |
| 503 · A Daring Rescue | 56,34 | 59,94 | +6,4 % | 17,72 | 16,15 | 12,56 | 16,94 | 17,30 | 1 |
| 406 · Duel by the Dragon | 59,94 | 59,94 | 0,0 % | 16,16 | 15,12 | 11,39 | 17,08 | 17,36 | 1 |
| 500 · A Hazardous Path | 59,94 | 59,94 | 0,0 % | 16,21 | 15,05 | 12,11 | 16,79 | 17,27 | 0 |
| 203 · Murray's Big Gamble | 59,94 | 59,94 | 0,0 % | 16,13 | 14,67 | 11,34 | 16,79 | 16,95 | 0 |
| 505 · A Temporary Truce | 57,15 | 59,94 | +4,9 % | 16,85 | 14,66 | 11,13 | 17,24 | 17,42 | 1 |
| 306 · A Ghastly Voyage | 59,94 | 59,94 | 0,0 % | 14,87 | 13,76 | 9,05 | 16,73 | 21,28 | 1 |
| 304 · Piranha Lake | 59,94 | 59,94 | 0,0 % | 14,38 | 12,75 | 9,89 | 16,92 | 17,43 | 0 |
| 403 · The Unseen Foe | 59,94 | 59,94 | 0,0 % | 15,01 | 12,28 | 9,01 | 16,69 | 16,75 | 0 |
| 508 · A Strange Reunion | 59,94 | 59,94 | 0,0 % | 13,00 | 12,24 | 9,11 | 17,33 | 17,68 | 0 |
| 401 · Inside the Stronghold | 59,94 | 59,94 | 0,0 % | 12,46 | 11,74 | 8,22 | 16,69 | 17,11 | 0 |
| 303 · A Grave Undertaking | 59,94 | 59,94 | 0,0 % | 13,46 | 11,65 | 8,39 | 16,68 | 17,21 | 0 |
| 205 · Two to Tango | 59,93 | 59,94 | 0,0 % | 11,91 | 11,15 | 8,01 | 16,69 | 17,14 | 0 |
| 105 · The Fire Down Below | 59,93 | 59,94 | 0,0 % | 11,83 | 10,85 | 8,07 | 16,68 | 16,92 | 0 |
| 202 · Boneyard Casino | 59,94 | 59,94 | 0,0 % | 11,21 | 10,56 | 6,99 | 16,68 | 16,68 | 0 |
| 405 · Rapid Fire Assault | 59,94 | 59,94 | 0,0 % | 9,99 | 9,66 | 7,32 | 16,68 | 16,95 | 0 |
| 300 · The Dread Swamp Path | 59,94 | 59,94 | 0,0 % | 10,78 | 9,63 | 7,11 | 16,68 | 16,68 | 0 |
| 102 · High Class Heist | 59,94 | 59,94 | 0,0 % | 10,35 | 9,49 | 6,98 | 16,69 | 17,33 | 0 |
| 104 · A Cunning Disguise | 59,94 | 59,94 | 0,0 % | 10,14 | 9,39 | 7,18 | 17,08 | 17,45 | 0 |
| 307 · Down Home Cooking | 59,94 | 59,94 | 0,0 % | 7,88 | 7,86 | 5,25 | 16,95 | 17,38 | 0 |
| 504 · Bentley Comes Through | 59,94 | 59,94 | 0,0 % | 7,96 | 7,74 | 3,66 | 17,39 | 17,46 | 0 |
| 106 · Treasure in the Depths | 59,94 | 59,94 | 0,0 % | 4,71 | 4,35 | 2,49 | 16,69 | 16,70 | 0 |

## Aporte de cada cambio

FPS medios con 79 intervalos por entrada. Cada fila incorpora los cambios de las anteriores. Las diferencias pequeñas deben interpretarse con cautela por la duración del tramo y la variación del tiempo simulado.

| Variante | 107 | 201 | 402 | 502 |
| `---` | `---`: | `---`: | `---`: | `---`: |
| Referencia (`PierCut-sweep.csv`) | 39,54 | 46,38 | 49,95 | 53,63 |
| Reutilización exacta de vértices (`BerthWeld-sweep.csv`) | 41,84 | 48,58 | 52,11 | 55,63 |
| Omisión de reverberación vacía (`BerthRoom-sweep.csv`) | 42,04 | 49,02 | 51,93 | 56,28 |
| Listas GX desde 72 índices (`BerthList-sweep.csv`) | 43,40 | 50,90 | 55,43 | 59,32 |
| Listas GX desde 36 índices y hasta 10 páginas (`Cove36-sweep.csv`) | 43,85 | 51,55 | 56,38 | 59,48 |

La variante de audio por sí sola cedió 0,18 FPS en Flaming Temple of Flame. El resultado final mejoró los cuatro tramos largos principales. Se conserva el cambio de audio por el ahorro en los otros tres tramos y porque la comparación del mezclador verificó sus salidas y sus retardos.

## Perfil específico de CPU y envío a GX

Medianas de una ejecución instrumentada de 60 cuadros por mapa, sin los primeros 18. Se recuperó una muestra por índice de cuadro disponible en los volcados de Dolphin. Los tiempos de esta prueba incluyen el coste de sus propios contadores. La prueba de rendimiento de las tablas anteriores acumula todos los intervalos en el propio programa y se ejecuta por separado.

| Indicador en The Gunboat Graveyard | Antes | Final |
| `---` | `---`: | `---`: |
| Cuadros recuperados | 22,0 | 27,0 |
| Contactos y resolución, ms | 2,010 | 1,865 |
| Actualización de objetos, ms | 0,221 | 0,208 |
| Transformación de mallas con huesos, ms | 1,195 | 1,155 |
| Resto de transformaciones, ms | 3,051 | 2,713 |
| Iluminación de mallas, ms | 5,295 | 4,623 |
| Envíos de geometría | 1088,0 | 1087,0 |
| Enlaces de textura | 1623,5 | 1625,0 |
| Cambios de configuración TEV | 48,0 | 48,0 |
| Geometría y llamadas en FIFO, KiB | 1573,0 | 781,0 |
| Comandos leídos desde listas, KiB | 0,0 | 609,0 |
| Rangos de vértices escritos, KiB | 910,0 | 848,0 |
| Espera de sincronización GX y copia, µs | 13,0 | 6,0 |
| Espera de página de vídeo, µs | 0,0 | 0,0 |
| Transición de nivel, ms | 2275,8 | 2290,4 |

La reducción de 1.573 a 781 KiB en la parte medida del FIFO equivale a un 50,3 % menos de comandos y atributos que la CPU debe enviar directamente en ese tramo. La GPU sigue leyendo las listas y los atributos. Las cifras no incluyen todos los comandos de estado ni el tráfico real del bus. Los relojes y fallos de caché gráfica consultados en Dolphin devolvieron cero y se consideran indisponibles. La medición de transformaciones con huesos incluye posiciones y normales. No se ha separado todo el coste del sistema de animación ni el de las interrupciones. El tiempo de transición incluye trabajo de carga e inicialización y se excluye del tiempo de juego.

En Burning Rubber subió la mediana de espera de copia y sincronización de 18 a 87 µs y la de transformación con huesos de 1,109 a 1,379 ms. El intervalo medio total y el peor intervalo mejoraron en la prueba larga. Esas fases y el coste de lectura de listas deben volver a medirse en hardware.

## Controles de fidelidad

- **Datos de entrada.** [meshcheck.py](../../wii/test/meshcheck.py) examinó 38.963 submallas rígidas cargadas en las 43 entradas. Los registros de vértice pasaron de 2.137.458 a 1.662.746. Se conservaron los 1.356.219 triángulos y su orden. Las 4.068.657 esquinas remitieron a registros idénticos de 80 bytes, sin diferencias. Los recuentos incluyen las cargas repetidas de recursos compartidos entre niveles. En Gunboat los registros procesados pasaron de 82.896 a 66.999 y se conservaron 50.899 triángulos.
- **Imagen.** Coincidieron las sumas de comprobación de los 480 cuadros del búfer YUV de 640 × 480, incluida la interfaz. Se alternó la ruta directa sin reutilización de vértices con la ruta final dentro del mismo ejecutable. Se tomaron 60 cuadros por mapa en 107, 201, 402, 502, 306, 504, 207 y 404 a paso fijo de 1/30 s solo para el control visual. En esta etapa seguía pendiente explicar la variación de imagen en Muggshot's Turf entre ejecutables diferentes. La investigación posterior se documenta en [Reef](RENDIMIENTO-MARGEN.md). No se han cotejado los cuadros directamente con la consola PS2.
- **Audio.** BerthWet verificó la implementación de reverberación de esa etapa frente al cálculo escalar. Coincidieron 4.983.264 lecturas PCM y 5.058.560 valores de canales. La prueba de retardos incluyó una señal sintética y 11.836 cuadros de audio con salida de reverberación no nula. La última modificación, posterior a esa prueba, se limitó al envío de geometría y a la instrumentación.
- **Alcance.** La campaña completa y el margen de CPU y GPU en una Wii física siguen sin verificarse. Las mediciones se hicieron en Dolphin.

## Método y perfiles de Cove

Las pruebas de velocidad usan el reloj de la Wii emulada, sin aumentar la frecuencia de Broadway ni fijar el paso del juego. Se permite que el PC ejecute Dolphin a su máxima velocidad. El contador de trabajo usa 1.012.500 ciclos de la base de tiempo por 1/60 s. La señal NTSC establece un techo de presentación de aproximadamente 59,94 Hz, unos 16,683 ms. Se distingue esa cadencia del presupuesto interno. Cumplir la media no garantiza una buena cadencia ni tiempo libre suficiente en el hardware.

En el barrido se solicitaron 64 cuadros por entrada, y en las pruebas largas 246. Se excluyeron los primeros 18 cuadros y los ocho reservados para lectura. Tres escenas auxiliares quedan fuera del total de 43. Se utilizaron ejecutables de diagnóstico para el port. La recompilación CoveVerify coincide byte por byte con Cove36.

Los diagnósticos guardaron en `engine/out` el barrido `CoveSweep`, las cuatro entradas principales en `CoveLong`, las adicionales en `CoveExtra` y el muelle en `CovePier`. `HarborPrev` y `CovePost` identifican los perfiles de referencia y final. `CoveFace` corresponde a la comparación de caras.

Estas órdenes leían los registros locales desde `wii/`. La última comprobación devuelve un código distinto de cero si faltan mapas, existen excesos o las mediciones carecen del contador de 1/60 s.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

~~~powershell
python -B test/sweep.py CutSweep CoveSweep
python -B test/sweep.py CutLong CoveLong
python -B test/sweep.py CutPier CovePier
python -B test/sweep.py CoveExtraPrev CoveExtra
python -B test/pipeline.py HarborPrev
python -B test/pipeline.py CovePost
python -B test/meshcheck.py CoveFace --all
python -B test/checkxfb.py CoveA CoveB --frames 60
python -B test/checkmix.py BerthWet
python -B test/sweep.py --budget60 CoveSweep CoveLong CovePier CoveExtra
~~~

Para crear perfiles se usa [levels.py](../../wii/test/levels.py) con una modalidad por vez. Se compila con `--sweep` para tiempos, añadiendo `--run-in` para el muelle, `--pipeline --gp-probe` para el perfil de fases, `--dual --lockstep --xfb` para la imagen y `--mesh-check` para el cargador. La referencia se selecciona con `--before-berth` y requiere los objetos conservados en `engine/out/preHarbor`. Los perfiles se ejecutan en serie porque comparten la misma tarjeta virtual de pruebas.

# Wii · Geometría móvil, transmisores y sonido

> **Archivo histórico · Wave · Movimiento y sonido.** Tide y Wave identifican los ensayos tras Lamp. La variación en Muggshot’s Turf se investigó en [Reef](RENDIMIENTO-MARGEN.md).
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

En Dolphin, 35 de 43 mapas respetaron el límite de trabajo de 1/60 s en todas las muestras, frente a 32 en la [medición anterior](RENDIMIENTO-LUCES.md). De 4.494 intervalos, los que superaron 16,667 ms bajaron de 1.260 a 626 (−50,3 %). Con el objetivo más estricto de 16 ms, pasaron 35 mapas y hubo 798 excesos, frente a 1.626 antes.

En esta batería, Straight to the Top, Descent into Danger y The King of the Hill se sumaron a los mapas que cumplieron el presupuesto. Ninguno de los 32 que lo cumplían antes perdió esa condición. La media de trabajo en la entrada de cada uno de los 43 mapas bajó en el barrido corto. Estos resultados se limitan a los tramos medidos. Falta recorrer la campaña completa y medir el margen de CPU y GPU en una Wii física.

## The Gunboat Graveyard

En la entrada, los FPS pasaron de 47,54 a 51,20. En la ruta con movimiento, pasaron de 46,99 a 50,63 (+7,7 %). El dibujo del mundo en esa ruta pasó de 15,56 a 14,25 ms. La CPU emulada dedicó una media de 19,72 ms al trabajo del cuadro. Habría que ahorrar otros 3,05 ms de media para entrar en el presupuesto de 1/60 s, y reducir también los picos.

El recorrido inicia el avance desde el cuadro 24 cuando el control está disponible y ejecuta dos secuencias de doble salto. El reloj normal del juego hace que el mismo número de muestras pueda abarcar distancias distintas. Gunboat acumuló 478 de los 626 excesos. Los 478 intervalos requirieron más de 16,667 ms.

## Pruebas largas de los 11 mapas

Se midieron 220 intervalos por fila. Los tiempos se expresan en milisegundos. Trabajo abarca desde la lectura del mando hasta antes de presentar la imagen. Dibujo mide el mundo. El percentil 95 y el pico miden el intervalo completo entre lecturas. La última columna muestra el cambio en el número de cuadros con más de 16,667 ms de trabajo.

| Tramo | FPS antes | FPS Wave | Trabajo antes | Trabajo Wave | Dibujo Wave | P95 | Pico | Excesos |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 107 · Muelle en movimiento | 46,99 | 50,63 | 21,25 | 19,72 | 14,25 | 20,75 | 41,03 | 220 → 220 |
| 107 · The Gunboat Graveyard | 47,54 | 51,20 | 21,00 | 19,50 | 14,14 | 20,31 | 21,51 | 220 → 220 |
| 502 · Burning Rubber | 53,17 | 56,46 | 18,53 | 16,93 | 12,20 | 20,31 | 23,21 | 158 → 103 |
| 207 · Back Alley Heist | 59,49 | 59,94 | 16,77 | 15,70 | 12,02 | 16,69 | 17,23 | 150 → 1 |
| 402 · Flaming Temple of Flame | 59,69 | 59,94 | 16,61 | 15,56 | 11,61 | 16,82 | 17,87 | 112 → 2 |
| 108 · The Eye of the Storm | 59,33 | 59,94 | 16,63 | 14,98 | 11,38 | 16,92 | 17,65 | 107 → 2 |
| 201 · Muggshot's Turf | 55,88 | 59,94 | 17,32 | 14,53 | 10,05 | 16,69 | 21,47 | 128 → 3 |
| 506 · Sinking Peril | 59,07 | 59,67 | 15,33 | 14,25 | 9,51 | 17,84 | 18,65 | 54 → 34 |
| 206 · Straight to the Top | 59,94 | 59,94 | 14,96 | 14,08 | 10,40 | 16,70 | 17,49 | 3 → 0 |
| 306 · A Ghastly Voyage | 59,94 | 59,94 | 13,29 | 11,23 | 7,42 | 16,69 | 17,21 | 2 → 1 |
| 404 · The King of the Hill | 59,94 | 59,94 | 11,24 | 10,30 | 8,29 | 16,69 | 17,08 | 1 → 0 |
| 305 · Descent into Danger | 59,94 | 59,94 | 10,85 | 9,72 | 7,17 | 16,73 | 17,68 | 1 → 0 |

The Unseen Foe se incluyó como control de regresión en las repeticiones de 220 intervalos. El trabajo medio pasó de 11,21 a 10,62 ms, sin excesos en esa prueba.

## Mapas aún fuera de presupuesto

Este recuento combina los ensayos largos y los 38 intervalos por mapa del barrido. En el resumen de los 43 mapas (`WaveSummary.csv`), los FPS y tiempos de entrada corresponden a la prueba larga cuando existe. La columna de muestras totales incluye además el muelle en el caso de Gunboat.

| Mapa | Muestras | Excesos antes | Excesos Wave | Más de 16 ms Wave |
| `---` | `---`: | `---`: | `---`: | `---`: |
| The Gunboat Graveyard | 478 | 478 | 478 | 478 |
| Burning Rubber | 258 | 175 | 103 | 129 |
| Sinking Peril | 258 | 55 | 34 | 45 |
| Muggshot's Turf | 258 | 129 | 4 | 25 |
| The Eye of the Storm | 258 | 109 | 2 | 10 |
| A Ghastly Voyage | 258 | 3 | 2 | 2 |
| Flaming Temple of Flame | 258 | 125 | 2 | 65 |
| Back Alley Heist | 258 | 178 | 1 | 44 |

## Cambios aplicados

- [Geometría](../../wii/engine/geometry_memory.py) y [comparación de vértices](../../wii/engine/weld.inc). Se amplió la reutilización de registros idénticos a piezas móviles y con esqueleto que no tienen desplazamientos de pose ni deformaciones dependientes del índice. Se comparan los 80 bytes, incluidos huesos, pesos, normales, UV y color. Cada cara conserva orden y atributos.
- [Transformación](../../wii/engine/rigidpairs.inc) e [iluminación](../../wii/engine/pairs05.inc). Broadway lee juntas la componente Z de la posición y la X de la normal. Se conservan las UV de una página válida si el desplazamiento coincide. Las constantes de niebla se actualizan al preparar la cámara.
- [Envío a GX](../../wii/engine/lighting.inc). Se reserva bajo demanda una página temporal de hasta 8.192 vértices (224 KiB) para piezas que se recalculan en cada envío. Se avanza sin sobrescribir datos enviados en el mismo cuadro. Se mantiene el envío directo si no hay espacio o no compensa indexar.
- [Transmisor](../../wii/engine/hud.py) y [puntos de interferencia](../../wii/engine/gui.c). Las bandas y puntos se agrupan conservando el orden de los triángulos, los colores y las llamadas aleatorias. Se evita reservar un vector por banda y repetir el ajuste de GX para cada punto.
- [Física](../../wii/engine/sim05.py.in). Se evita mover límites que ya están ordenados. Se conservan la comparación estricta en los cruces y el redondeo individual a precisión simple del solucionador. Los vectores auxiliares reservan espacio y se inicializan cuando se conoce el tamaño activo.
- [Efectos de sonido](../../wii/engine/audio_port.py.in). El secuenciador de efectos utiliza una secuencia aleatoria propia con la misma operación y rango que la biblioteca de Wii. Así, el número de pasos de audio procesados entre dos cuadros deja de consumir números aleatorios usados por animaciones y partículas. Puede cambiar qué variante de efecto se elige. Se mantuvieron los recursos de audio del usuario y el reloj normal de juego.
- El decodificador de efectos ADPCM localiza el primer bloque de fin antes de reservar el búfer y procesa las dos muestras de cada byte en el mismo orden. Conserva la historia del predictor entre pasadas del bucle. En el cuadro 19 de Descent into Danger, la actualización de sonido bajó de 19,768 a 6,937 ms en el perfil instrumentado. Los tiempos del perfil son independientes de la prueba de velocidad.

## Verificaciones y límites

- En los 43 mapas (`TideWeld-faces.csv`) se cotejaron 6.292.710 esquinas de 2.097.570 triángulos de las mallas elegibles. Ninguna cambió de atributos ni se perdió una cara. Se reutilizaron registros y el total que requería transformación en esas mallas pasó de 3.294.286 a 2.530.513.
- En los 11 mapas pesados, el [control por pares](../../wii/test/checkpairs.py) coincidió con la referencia en 3.812.504 vértices iluminados, 1.587.666 transformaciones rígidas y 9.339.710 muestras de niebla. No hubo diferencias en las cajas ni en la selección de luces.
- El [comparador de ADPCM](../../wii/test/checkadpcm.py) cotejó 59 efectos del juego, 1.586.368 muestras y 28 bucles. No hubo diferencias de muestras, resultados de decodificación ni límites de repetición.
- La [prueba de mezcla](../../wii/test/checkmix.py) WaveSound cotejó 3.259.268 muestras y 3.997.696 valores de los canales estéreo. No detectó discrepancias en esos valores ni errores de reverberación de un paso PCM o más.
- En la [comparación de imágenes](../../wii/test/checkxfb.py) de la misma compilación coincidieron 600 de 600 sumas de comprobación de imagen entre referencia y optimización (WaveSceneA y WaveSceneB), más 192 de 192 en el muelle en movimiento (WavePierA y WavePierB). Se leyó el búfer XFB de 640 × 480 con la interfaz del juego, antes de superponer la telemetría. En los 449 cuadros con datos de entrada comunes coincidieron las matrices de cámara, las de modelo y el recuento de piezas.
- El orden fue 107, 201, 402, 502, 306, 504, 207, 404, 108 y 206, con códigos en hexadecimal. Al independizar la secuencia aleatoria del audio en la prueba TideFxA frente a TideFxB dejaron de aparecer las 109 discrepancias de The Eye of the Storm y Straight to the Top que se habían reproducido al encadenar esos mapas. La comparación final confirmó el resultado.
- **Variación en Muggshot's Turf.** Al comparar compilaciones distintas, las firmas de imagen cambiaron en 33 de 60 cuadros entre TideFxB y TideSceneB. Frente a WaveSceneB cambiaron 30 de 60 para TideFxB y 26 de 60 para TideSceneB. En los otros nueve mapas coincidieron las firmas de esas tres compilaciones. El [primer análisis](RENDIMIENTO-GUNBOAT.md) apuntó al letrero animado. [Reef](RENDIMIENTO-MARGEN.md) identificó posteriormente un problema de ancho del texto de la brújula. Falta comprobar el aspecto correcto con la PS2. Al comparar WaveSceneB con LampCameraX, la compilación anterior a la separación de la secuencia aleatoria, variaron las firmas de 9 de 10 mapas. La separación puede alterar animaciones y partículas frente a esa compilación. Solo 107 coincidió en los 60 cuadros de esa comparación.

La comparación es interna al port. No se ha demostrado la equivalencia visual 1:1 con una PS2 de referencia. Se mantuvieron la salida NTSC 480i de 640 × 480, las texturas y las sombras.

## Método y perfiles de Wave

Se usó Dolphin con la frecuencia normal de la Wii emulada y la tarjeta virtual de pruebas del proyecto. La salida NTSC limita la presentación a unos 59,94 Hz. El presupuesto se evalúa en cada cuadro con 1.012.500 ciclos del reloj base. Se excluyeron tres escenas auxiliares del recuento de mapas. La prueba corta usa 64 cuadros por entrada y la larga 246. En ambas se excluyen los primeros 18 y los ocho reservados a la lectura. Solo las pruebas de imagen usan un avance fijo de 1/30 s.

En [levels.py](../../wii/test/levels.py), `--sweep` mide los tiempos y `--run-in` añade el movimiento. `--before-tide` selecciona los objetos de la referencia anterior. El ejecutable recompilado con ellos coincide byte a byte con LampActor. La recompilación WaveCheck coincide con el ejecutable de diagnóstico TideWave. Para las imágenes se usan `--dual --lockstep --xfb` y los modos scalar y metrics, con `--inputs` para cotejar matrices. El control scalar también activa el envío anterior del transmisor y la selección anterior de luces. Los perfiles se ejecutan en serie.

El barrido se identificó como `WaveSweep`, las entradas principales como `WaveLong`, el muelle como `WavePier`, los mapas adicionales como `WaveExtra` y las repeticiones como `WaveRisk`.

Estas órdenes se usaban desde `wii/` con los registros locales. El último comando devuelve un código de error si hay muestras fuera del presupuesto.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

~~~powershell
python -B test/sweep.py LampLong WaveLong
python -B test/sweep.py LampPier WavePier
python -B test/sweep.py LampExtra WaveExtra
python -B test/sweep.py LampRisk WaveRisk
python -B test/sweep.py LampSweep WaveSweep
python -B test/meshcheck.py TideWeld --all
python -B test/checkpairs.py TideNormalQA
python -B test/checkadpcm.py TideDecode
python -B test/checkmix.py WaveSound
python -B test/checkxfb.py WaveSceneA WaveSceneB --frames 60 --inputs
python -B test/checkxfb.py WavePierA WavePierB --frames 192
python -B test/sweep.py --budget60 WaveSweep WaveLong WaveExtra WavePier WaveRisk
~~~

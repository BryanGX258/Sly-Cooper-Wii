# Wii · Margen de rendimiento y sincronización vertical

> **Archivo histórico · Reef · Margen sin espera vertical.** Reef compara tiempos con vídeo sincronizado. ReefCap mide capacidad. La investigación sobre el pico del muelle continúa en [Foam](../performance/muelle.md).
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

En Dolphin, 39 de 43 mapas mantuvieron el trabajo de cada cuadro por debajo del límite de 1/60 s en los tramos medidos, frente a 35 en la [prueba anterior](RENDIMIENTO-MOVIMIENTO.md). Los cuadros por encima del límite bajaron de 626 a 484 sobre 4.494 (−22,7 %). Con el objetivo de 16 ms pasaron 38 mapas y los cuadros fuera de ese presupuesto bajaron de 798 a 585.

**37 de 43 mapas promediaron al menos 75 FPS en la prueba sin espera de pantalla** al combinar sus tramos por tiempo total. Para juzgar la estabilidad importan también los picos. El registro local por mapa `ReefSummary.csv` separaba la medida con sincronización de la capacidad de procesar cuadros completos. No se certifican 60 FPS sostenidos durante la campaña completa, ni el margen de una Wii física, ni equivalencia visual 1:1 con PS2.

## Cómo interpretar el objetivo de 75 FPS

- La [presentación normal](../../wii/engine/wii_host.c) usa dos búferes de salida y vídeo NTSC 480i de 640 × 480. Se prepara el cuadro siguiente y, si aún queda una imagen pendiente, se espera a la sincronización vertical antes de reutilizar la página. Se mantiene la cadencia de unos 59,94 campos por segundo. Las cifras de FPS con sincronización se refieren al ritmo del motor limitado por la salida entrelazada.
- Un cuadro de 75 FPS ocupa 13,33 ms. Quedan 3,33 ms respecto al presupuesto de 16,67 ms, un 20 % del tiempo. Cuanto menos tarde en terminar el cuadro, mayor será el margen. Una media de 75 todavía puede incluir cuadros de más de 16,67 ms.
- Las pruebas con sincronización contabilizan el trabajo desde la entrada del mando hasta justo antes de presentar. Se mide también el tiempo entre inicios de cuadros, con la espera vertical incluida. En [la prueba de capacidad](../../wii/test/capacity.py), durante el intervalo medido la pantalla conserva el frente anterior. El motor sigue actualizando, dibujando, copiando cada imagen al búfer trasero y esperando a GX_DrawDone. Se mide desde el principio de cada cuadro hasta el del siguiente, con el reloj normal. No se fuerza la velocidad del procesador emulado ni se altera el límite temporal de la lógica. Esta prueba es independiente de la presentación del juego y de los FPS del PC.
- Los recorridos se repiten con los mismos mandos y número de cuadros. La simulación y el secuenciador de sonido dependen del tiempo. Entre dos pruebas puede variar el instante de un evento y la distancia avanzada. Las medidas de velocidad y las comprobaciones de imagen se hacen por separado.

En la prueba de capacidad, 33 de los 43 mapas completaron **todas** sus muestras en 13,33 ms o menos. Sinking Peril ilustra la diferencia. Promedió 77,51 FPS en los 258 intervalos combinados, pero dos superaron 16,67 ms sin límite de presentación. Con sincronización, tres cuadros excedieron ese presupuesto de trabajo.

## Los ocho mapas y el recorrido del muelle

Cada fila incluye 220 intervalos por prueba. Los FPS de las dos primeras columnas usan sincronización. El trabajo medio y la cantidad de cuadros que tardaron más de 16,67 ms corresponden a la prueba normal. Las cuatro últimas columnas incluyen la copia y la espera de GPU sin limitar la producción de cuadros a la cadencia del televisor. P95 es el percentil 95 del intervalo completo. Los tiempos están en milisegundos.

| Tramo | FPS antes | FPS Reef | Trabajo | Excesos antes → Reef | FPS sin límite | Media | P95 | Más de 13,33 |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 107 · Muelle en movimiento | 50,63 | 56,32 | 17,72 | 220 → 190 | 56,35 | 17,74 | 18,59 | 220 |
| 107 · The Gunboat Graveyard | 51,20 | 56,91 | 17,54 | 220 → 192 | 57,06 | 17,53 | 18,21 | 220 |
| 502 · Burning Rubber | 56,46 | 58,76 | 15,41 | 103 → 69 | 66,70 | 14,99 | 18,35 | 173 |
| 402 · Flaming Temple of Flame | 59,94 | 59,94 | 14,57 | 2 → 0 | 67,83 | 14,74 | 15,51 | 220 |
| 207 · Back Alley Heist | 59,94 | 59,94 | 14,70 | 1 → 0 | 67,95 | 14,72 | 15,13 | 220 |
| 201 · Muggshot's Turf | 59,94 | 59,94 | 13,88 | 3 → 1 | 71,97 | 13,89 | 15,76 | 173 |
| 108 · The Eye of the Storm | 59,94 | 59,94 | 13,66 | 2 → 0 | 72,75 | 13,75 | 14,54 | 149 |
| 506 · Sinking Peril | 59,67 | 59,94 | 13,26 | 34 → 3 | 75,88 | 13,18 | 16,27 | 88 |
| 306 · A Ghastly Voyage | 59,94 | 59,94 | 10,34 | 1 → 0 | 91,71 | 10,90 | 14,74 | 46 |

**The Gunboat Graveyard** pasó de 51,20 a 56,91 FPS a la entrada, y de 50,63 a 56,32 en movimiento (+11,2 %). En el muelle, el dibujo del mundo bajó de 14,25 a 12,93 ms. En la prueba sin esperas de pantalla falta ahorrar de media 4,41 ms por cuadro para 75 FPS, además de reducir el pico de 38,93 ms. En la prueba normal, este mapa concentró 411 de los 484 cuadros por encima de 16,67 ms de trabajo.

## Mapas que requieren más margen o aún tienen picos de trabajo

Se combinaron los tramos de cada mapa sumando cuadros y duración. Las tres primeras escenas auxiliares quedan fuera. Se midieron 38 intervalos por mapa en el barrido, 220 adicionales en 12 mapas y otros 220 en la ruta de doble salto en el muelle. Las columnas de capacidad son de la prueba sin espera. La última columna es el número de excesos de trabajo en la prueba normal.

| Mapa | Muestras | FPS sin límite | Media ms | Máximo ms | Más de 13,33 ms | Trabajo mayor de 16,67 ms |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| The Gunboat Graveyard | 478 | 56,91 | 17,57 | 38,93 | 478 | 411 |
| Burning Rubber | 258 | 67,24 | 14,87 | 19,25 | 206 | 69 |
| Back Alley Heist | 258 | 67,82 | 14,75 | 15,85 | 258 | 0 |
| Flaming Temple of Flame | 258 | 67,96 | 14,71 | 15,73 | 258 | 0 |
| Muggshot's Turf | 258 | 71,97 | 13,89 | 20,44 | 204 | 1 |
| The Eye of the Storm | 258 | 73,05 | 13,69 | 15,04 | 173 | 0 |
| Sinking Peril | 258 | 77,51 | 12,90 | 16,96 | 88 | 3 |

En las pruebas sincronizadas, The Eye of the Storm, Back Alley Heist, A Ghastly Voyage, Flaming Temple of Flame se sumaron a los que cumplieron el presupuesto de trabajo de 1/60 s. Ninguno de los 35 anteriores lo perdió. Los 43 bajaron su tiempo medio de trabajo en el barrido corto.

En el muelle, el pico de trabajo coincidió con un aumento de unos 1,75 MiB de memoria ocupada en MEM2. En WavePier ocurrió en el cuadro 83 y en ReefPier en el 90. En este último, el juego dedicó unos 30,25 ms al dibujo, frente a 13,25 ms en los cuadros adyacentes. El perfil de esa ruta (`ReefDockPT-pipeline.csv`) indica que en el cuadro 90 se hicieron 1.083 envíos frente a una mediana de 1.084. En ese cuadro el intervalo de iluminación fue de 9,297 ms frente a 3,281 ms de mediana, el de transformación sin esqueleto de 5,148 frente a 2,124 ms y la espera a GX de 0,026 frente a 0,013 ms. La coincidencia con la subida de memoria no establece la causa. Los tiempos por sección pueden incluir interrupciones de otros subsistemas. El perfil con contadores se ejecuta por separado y no se usa para calcular FPS.

## Cambios de motor

- [Costuras de textura](../../wii/engine/weld.inc) y [reutilización de normales](../../wii/engine/lighting.inc). Las piezas rígidas aptas conservan registros completos e índices equivalentes. Se ordenan por normal y se identifican vértices con los mismos primeros 40 bytes de posición, normal y color. Solo se comparten la posición transformada y las dos palabras de color. Cada esquina conserva sus propias UV. Los datos dependientes de índice, las deformaciones y las poses quedan fuera de esta agrupación. Un bloque acotado de 48 KiB guarda las indicaciones de reutilización. Si se agota, se sigue calculando la pieza completa.
- [Transformaciones](../../wii/engine/rigidpairs.inc) y [mezcla de huesos](../../wii/engine/skinpairs.inc). Se aprovechan pares de normales idénticas y se evalúan dos componentes de cada columna de la matriz simultáneamente. Se conserva el orden de las influencias. La [niebla](../../wii/engine/pairs05.inc) tiene una ruta específica cuando todo el intervalo de distancias diminutas queda dentro de la zona sin niebla.
- [Contornos](../../wii/engine/edgemap.inc) y [sombras](../../wii/engine/fx.inc). Se proyecta cada extremo distinto una vez por dibujo. Se conservan el orden de los cuatro puntos de adyacencia y la prueba de orientación. Las piezas grandes siguen usando la ruta original. En la silueta se evita una llamada a la función de redondeo para el comienzo de un tramo de píxeles con coordenadas acotadas.
- [Texturas](../../wii/engine/gx.c) y [envío a GX](../../wii/engine/raster.c). Si el formato, tamaño, filtros y repetición de dos texturas del mundo son idénticos en la misma unidad, se actualiza solo la dirección. El primer envío, los cambios de formato, los cambios de vista, las máscaras y la interfaz conservan la carga de estado completa. La ruta de referencia en el diagnóstico sigue usando la carga completa.
- [Contactos físicos](../../wii/engine/sim05.py.in). Los grupos pequeños reutilizan las reservas de memoria entre llamadas. Se reinician los datos, índices y enlaces. Los grupos grandes y las llamadas anidadas conservan almacenamiento propio. Las operaciones de multiplicación, suma y resta del solucionador se redondean por separado con instrucciones de precisión simple. No se han cambiado los umbrales de salto ni de colisión.
- [Audio](../../wii/engine/audio_port.py.in). La envolvente de cada voz avanza por eventos. Los efectos grandes pueden precargarse en un máximo conjunto de 1,25 MiB de MEM2 cuando hay espacio. Se conserva la lectura normal si no hay margen. Dentro de un bucle ADPCM, un bloque con predictor cero permite reutilizar la cola que ya se decodificó. En el cuadro 113 de Burning Rubber, el trabajo medido bajó de 23,1 a 13,8 ms y la actualización del mundo de 10,75 a 3,0 ms. El nuevo pico de ese tramo ocurre en el cuadro 116.
- [Brújula de los prismáticos](../../wii/engine/hud.py). La medición del ancho interpretaba la dirección de una entrada de la tabla como una cadena. En Muggshot's Turf la posición del texto variaba al cambiar el enlace. Se corrigió la lectura y se usan los textos localizados 71 a 78 de la edición PAL cargada, con las abreviaturas de reserva si faltan. La atribución anterior al letrero del escenario queda corregida para esta secuencia.

## Verificaciones de fidelidad

- El [control del cargador](../../wii/test/meshcheck.py) verificó los 43 mapas (`ReefFaces-faces.csv`). Coincidieron los atributos de 6.292.710 esquinas de 2.097.570 triángulos. No se eliminó ninguna cara del conjunto examinado.
- En el [control de envolventes](../../wii/test/checkenvelope.py) coincidieron los nueve campos en 9.475 actualizaciones de efectos y 13.474 de música, más 4.096 casos sintéticos por cada tipo. El [control de audio](../../wii/test/checkadpcm.py) comprobó 38 decodificaciones, 1.399.776 muestras, 19 bucles y nueve lecturas de caché sin detectar diferencias.
- Con la corrección del ancho de brújula, ReefCompass y ReefAlt coincidieron en los 120 cuadros comunes de 107 y 201. Al incorporar los textos PAL, cambiaron 36 cuadros de 201 respecto a la prueba de etiquetas anteriores. La referencia con etiquetas PAL (ReefLabel) y la prueba posterior de huesos, contornos y física (ReefAudit) coincidieron en los 600 cuadros.
- En los ocho mapas de mayor carga, el [control numérico](../../wii/test/checkpairs.py) cotejó 3.567.565 evaluaciones de iluminación, 2.421.009 transformaciones de vértices y 8.866.846 muestras de niebla. No hubo discrepancias en posición, UV, normales, selección de luces, límites de las mallas, color ni niebla.
- [Comprobación final de imagen](../../wii/test/checkxfb.py). Las sumas del búfer XFB completo, incluida la interfaz, coincidieron en 600 de 600 cuadros al encadenar 107, 201, 402, 502, 306, 504, 207, 404, 108 y 206 en ese orden. También coincidieron en 192 de 192 cuadros en movimiento en el muelle. Se compararon las rutas de referencia y optimizada dentro del mismo ejecutable. Hubo 467 cuadros con registros de entrada comunes en la secuencia larga y coincidieron la cámara, las matrices de modelo y la cantidad de piezas. Entre ejecutables distintos, ReefLabel y ReefSceneB también coincidieron en los 600 cuadros, incluidos los 60 de Muggshot's Turf.

Estas comparaciones se hacen entre rutas de cálculo y compilaciones del port, con los recursos locales del juego. La referencia de imagen usa el mismo estado de simulación y cámara, con avance fijo de 1/30 s solo en los diagnósticos visuales. Ninguna comparación interna sustituye a la prueba directa con el original de PS2.

## Método y perfiles de Reef

Se usaron el [comparador de resultados](../../wii/test/headroom.py) y la [prueba de capacidad](../../wii/test/capacity.py). Se usó la tarjeta virtual del proyecto y el mismo perfil NTSC de Dolphin, sin aumentar la frecuencia de la Wii emulada. ReefLight y la recompilación ReefCheck dieron el mismo ejecutable de diagnóstico byte por byte. El cronómetro se basa en 60.750.000 pulsos por segundo. El umbral de 75 FPS son 810.000 pulsos y el de 60 son 1.012.500.

| Grupo | Mapas en orden hexadecimal | Cuadros por mapa | Sincronizado | Sin espera |
| `---` | `---` | `---`: | `---` | `---` |
| Barrido | Catálogo completo | 64 | `ReefSweep` | `ReefCapSweep` |
| Principal | 107, 201, 402, 502 | 246 | `ReefLong` | `ReefCapLong` |
| Adicional | 207, 404, 108, 206 | 246 | `ReefExtra` | `ReefCapExtra` |
| Picos | 506, 403, 305, 306 | 246 | `ReefRisk` | `ReefCapRisk` |
| Muelle | 107 con avance y dos dobles saltos | 246 | `ReefPier` | `ReefCapPier` |

Se excluyen los primeros 18 cuadros y los ocho finales de recogida. Para crear un nuevo diagnóstico se usa [levels.py](../../wii/test/levels.py) con `--sweep`. Se agrega `--run-in` solo al recorrido del muelle y `--capacity` solo a las pruebas sin espera. Al usar `--capacity` también se pasa esa opción a [check_levels.py](../../wii/test/check_levels.py) y se lee con capacity.py, que exige una firma de telemetría distinta. Hay que utilizar un nombre de perfil nuevo en cada ejecución. El número de muestras procede de contadores del programa, aunque Dolphin omita capturas intermedias.

Estas órdenes se ejecutaban desde `wii/` con los perfiles de Reef y Wave. El penúltimo control devuelve error al detectar picos de trabajo. El último indica si falta el margen solicitado.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

~~~powershell
python -B test/meshcheck.py ReefFaces --all
python -B test/checkenvelope.py ReefEnv
python -B test/checkadpcm.py ReefSound --require-cache
python -B test/checkpairs.py ReefShape
python -B test/checkxfb.py ReefSceneA ReefSceneB --frames 60 --inputs
python -B test/checkxfb.py ReefPierA ReefPierB --frames 192
python -B test/sweep.py --budget60 ReefSweep ReefLong ReefExtra ReefPier ReefRisk
python -B test/headroom.py Wave Reef ReefCap --require75
~~~

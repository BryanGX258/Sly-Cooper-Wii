# Sly Raccoon en Wii · The Gunboat Graveyard y los mapas exigentes

> **Archivo histórico · Cut · Carrera y doble salto.** CutPier mide el recorrido del muelle. El diagnóstico de la brújula en [Reef](RENDIMIENTO-MARGEN.md) corrigió la hipótesis inicial sobre el letrero de Muggshot’s Turf.
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

En el muelle, con Sly corriendo y saltando, el rendimiento pasó de 37,10 a 39,45 FPS (+6,3 %). Los 220 cuadros del tramo superaron los 16 ms de trabajo. El dibujo del mundo sigue siendo la fase más costosa.

La referencia es el [análisis interno anterior](RENDIMIENTO-INTERNO.md). Se usó Dolphin en modo Wii, NTSC 480i a 640 × 480. Estos recorridos parciales del port no certifican los 60 FPS sostenidos, el margen real de CPU y GPU, la campaña completa ni la fidelidad 1:1 con la PS2.

## The Gunboat Graveyard en movimiento

Se mantuvo la palanca hacia delante desde el cuadro 24 cuando el jugador podía moverse. La prueba activó dos secuencias de doble salto según el reloj del juego. Sly salió del túnel y llegó a cubierta, donde apareció el guardia. El tiempo de simulación que abarcan 220 muestras depende del rendimiento. La ruta sirve para medir el coste durante el movimiento y puede presentar diferencias de posición entre cuadros del mismo índice.

| Medida en el recorrido | Antes | Cut |
| --- | ---: | ---: |
| FPS medios | 37,10 | 39,45 |
| Trabajo medio, ms | 26,92 | 25,32 |
| Dibujo medio, ms | 20,74 | 19,30 |
| P95 del intervalo, ms | 29,68 | 27,68 |
| Peor intervalo, ms | 50,21 | 46,71 |

Para alcanzar 16 ms de trabajo medio en este recorrido faltaba ahorrar 9,32 ms por cuadro, un 36,8 % del tiempo medido. El dibujo ocupaba el 76,2 % del trabajo. También hacía falta reducir los picos.

## Mediciones de 220 intervalos por entrada

Estas pruebas conservaron la cámara inicial del juego sin inyectar movimientos. Salvo los FPS y el cambio porcentual, los tiempos están en ms. La última columna cuenta los cuadros cuyo trabajo superó los 16 ms en Cut.

| Mapa | FPS antes | FPS Cut | Cambio | Trabajo antes | Trabajo Cut | Dibujo Cut | P95 | Pico | >16 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 107 · The Gunboat Graveyard | 36,89 | 39,48 | +7,0 % | 27,07 | 25,30 | 19,50 | 26,90 | 32,69 | 220 |
| 502 · Burning Rubber | 42,25 | 44,70 | +5,8 % | 23,64 | 22,34 | 16,16 | 27,99 | 47,03 | 216 |
| 201 · Muggshot's Turf | 46,58 | 49,29 | +5,8 % | 21,44 | 20,26 | 13,07 | 24,82 | 30,19 | 220 |
| 207 · Back Alley Heist | 47,09 | 49,42 | +5,0 % | 21,21 | 20,20 | 16,49 | 20,59 | 21,74 | 220 |
| 402 · Flaming Temple of Flame | 47,96 | 50,91 | +6,2 % | 20,82 | 19,61 | 15,62 | 20,66 | 20,95 | 215 |
| 108 · The Eye of the Storm | 51,97 | 54,75 | +5,3 % | 19,21 | 18,23 | 14,27 | 19,35 | 23,52 | 220 |
| 307 · Down Home Cooking | 59,94 | 59,94 | 0,0 % | 10,04 | 10,01 | 6,19 | 16,95 | 17,80 | 0 |
| 403 · The Unseen Foe | 59,94 | 59,94 | 0,0 % | 14,12 | 13,93 | 10,78 | 16,76 | 17,57 | 1 |
| 508 · A Strange Reunion | 59,94 | 59,94 | 0,0 % | 11,39 | 11,07 | 8,21 | 16,73 | 17,24 | 0 |
| 305 · Descent into Danger | 59,94 | 59,94 | 0,0 % | 13,11 | 12,42 | 9,70 | 16,69 | 30,77 | 1 |

En Burning Rubber el P95 aumentó de 27,30 a 27,99 ms pese a la mejora del promedio. En Descent into Danger se alcanzó el límite de refresco en promedio, con un pico de 30,77 ms.

## Prueba corta de las 43 entradas

| Indicador | Antes | Cut |
| --- | ---: | ---: |
| Trabajo medio, ms | 14,51 | 13,89 |
| Mapas con media ≥59 FPS | 31 | 32 |
| Mapas con media ≥59,9 FPS | 28 | 31 |
| Mapas con los 38 cuadros dentro de 16 ms de trabajo | 21 | 24 |
| Cuadros con más de 16 ms de trabajo de un total de 1.634 | 618 | 513 |

Bajó el trabajo medio en 40 de los 43 mapas. Los códigos hexadecimales con menos de 59 FPS de media fueron 107, 108, 201, 204, 206, 207, 402, 404, 502, 503, 505. Ninguna media cayó más de 0,1 FPS.

Se repitió la medición con 220 intervalos en los tres mapas donde aumentó el trabajo medio. La tabla muestra el cambio respecto a la medición anterior. Las cifras negativas indican un ahorro de tiempo.

| Entrada | Diferencia en 38 intervalos | Diferencia en 220 intervalos |
| --- | ---: | ---: |
| Down Home Cooking | 0,036 ms | -0,032 ms |
| The Unseen Foe | 0,567 ms | -0,184 ms |
| A Strange Reunion | 0,194 ms | -0,325 ms |

Al sumar las cinco pruebas de cada estado del motor, incluida la ruta con movimiento, 23 de 43 mapas cumplieron el presupuesto de trabajo en todos sus tramos medidos, frente a 21 antes. Hubo 2046 intervalos fuera de presupuesto de 4054 medidos, frente a 2158. Las entradas más exigentes tienen más muestras por las repeticiones. Conviene comparar los mapas por separado.

| Mapa | FPS antes | FPS Cut | Cambio | Trabajo antes | Trabajo Cut | Dibujo Cut | P95 | Pico | >16 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 107 · The Gunboat Graveyard | 37,88 | 39,96 | +5,5 % | 26,37 | 25,00 | 19,39 | 26,60 | 26,60 | 38 |
| 207 · Back Alley Heist | 46,51 | 48,96 | +5,3 % | 21,47 | 20,40 | 16,49 | 21,64 | 21,77 | 38 |
| 402 · Flaming Temple of Flame | 46,84 | 50,13 | +7,0 % | 21,32 | 19,92 | 14,91 | 20,85 | 20,88 | 38 |
| 502 · Burning Rubber | 48,06 | 50,87 | +5,8 % | 20,78 | 19,63 | 15,65 | 20,69 | 20,75 | 38 |
| 404 · The King of the Hill | 49,00 | 51,26 | +4,6 % | 20,38 | 19,48 | 16,86 | 20,37 | 20,66 | 38 |
| 201 · Muggshot's Turf | 47,75 | 51,63 | +8,1 % | 20,92 | 19,34 | 15,49 | 20,75 | 24,41 | 38 |
| 206 · Straight to the Top | 52,21 | 54,43 | +4,3 % | 19,12 | 18,34 | 14,49 | 19,70 | 20,05 | 38 |
| 503 · A Daring Rescue | 54,79 | 56,34 | +2,8 % | 18,22 | 17,72 | 14,05 | 18,40 | 18,53 | 38 |
| 204 · At the Dog Track | 54,48 | 56,80 | +4,3 % | 18,32 | 17,57 | 14,98 | 18,02 | 18,15 | 38 |
| 108 · The Eye of the Storm | 54,33 | 56,97 | +4,8 % | 18,38 | 17,52 | 13,91 | 17,90 | 21,53 | 38 |
| 505 · A Temporary Truce | 54,46 | 57,15 | +4,9 % | 18,01 | 16,85 | 13,21 | 18,84 | 18,85 | 27 |
| 302 · The Lair of the Beast | 59,30 | 59,53 | +0,4 % | 16,78 | 16,57 | 13,40 | 17,38 | 17,40 | 32 |
| 205 · Two to Tango | 59,94 | 59,93 | 0,0 % | 12,18 | 11,91 | 8,77 | 16,79 | 17,39 | 0 |
| 105 · The Fire Down Below | 59,94 | 59,93 | 0,0 % | 11,92 | 11,83 | 9,00 | 16,69 | 16,79 | 0 |
| 203 · Murray's Big Gamble | 58,63 | 59,94 | +2,2 % | 16,96 | 16,13 | 12,77 | 17,24 | 17,30 | 22 |
| 102 · High Class Heist | 59,94 | 59,94 | 0,0 % | 10,70 | 10,35 | 7,88 | 16,76 | 17,24 | 0 |
| 403 · The Unseen Foe | 59,94 | 59,94 | 0,0 % | 14,44 | 15,01 | 10,49 | 17,08 | 17,36 | 0 |
| 508 · A Strange Reunion | 59,94 | 59,94 | 0,0 % | 12,80 | 13,00 | 9,62 | 17,36 | 17,56 | 1 |
| 208 · Last Call | 59,94 | 59,94 | 0,0 % | 12,87 | 12,15 | 9,28 | 16,70 | 17,43 | 0 |
| 408 · Flame Fu! | 59,94 | 59,94 | 0,0 % | 12,73 | 11,73 | 7,86 | 16,76 | 17,18 | 0 |
| 202 · Boneyard Casino | 59,94 | 59,94 | 0,0 % | 11,55 | 11,21 | 7,79 | 16,69 | 16,79 | 0 |
| 405 · Rapid Fire Assault | 59,94 | 59,94 | 0,0 % | 11,58 | 9,99 | 7,69 | 16,69 | 17,33 | 0 |
| 106 · Treasure in the Depths | 59,94 | 59,94 | 0,0 % | 4,75 | 4,71 | 2,81 | 16,68 | 16,69 | 0 |
| 500 · A Hazardous Path | 59,82 | 59,94 | +0,2 % | 16,61 | 16,21 | 13,25 | 16,69 | 17,38 | 30 |
| 406 · Duel by the Dragon | 59,94 | 59,94 | 0,0 % | 16,55 | 16,16 | 12,43 | 17,60 | 17,76 | 17 |
| 506 · Sinking Peril | 59,94 | 59,94 | 0,0 % | 15,45 | 15,07 | 10,56 | 17,27 | 17,68 | 2 |
| 306 · A Ghastly Voyage | 59,89 | 59,94 | +0,1 % | 16,05 | 14,87 | 10,13 | 16,98 | 22,26 | 1 |
| 301 · The Swamp's Dark Center | 59,94 | 59,94 | 0,0 % | 16,06 | 14,82 | 10,75 | 16,73 | 16,99 | 0 |
| 308 · A Deadly Dance | 59,94 | 59,94 | 0,0 % | 15,68 | 14,68 | 12,01 | 16,69 | 17,27 | 0 |
| 407 · A Desperate Race | 59,94 | 59,94 | 0,0 % | 14,81 | 14,40 | 11,05 | 16,92 | 17,20 | 0 |
| 304 · Piranha Lake | 59,94 | 59,94 | 0,0 % | 15,04 | 14,38 | 11,47 | 16,69 | 16,69 | 0 |
| 303 · A Grave Undertaking | 59,94 | 59,94 | 0,0 % | 14,44 | 13,46 | 10,04 | 16,69 | 16,70 | 0 |
| 101 · Prowling the Grounds | 59,94 | 59,94 | 0,0 % | 13,94 | 13,08 | 9,59 | 16,68 | 17,08 | 0 |
| 103 · Into the Machine | 59,94 | 59,94 | 0,0 % | 13,65 | 13,05 | 9,85 | 16,69 | 17,08 | 0 |
| 401 · Inside the Stronghold | 59,94 | 59,94 | 0,0 % | 12,96 | 12,46 | 8,91 | 16,69 | 17,37 | 0 |
| 305 · Descent into Danger | 59,94 | 59,94 | 0,0 % | 12,07 | 11,92 | 8,81 | 17,33 | 30,23 | 1 |
| 300 · The Dread Swamp Path | 59,91 | 59,94 | +0,1 % | 11,54 | 10,78 | 8,31 | 16,73 | 16,87 | 0 |
| 104 · A Cunning Disguise | 59,94 | 59,94 | 0,0 % | 10,26 | 10,14 | 7,83 | 17,30 | 17,97 | 0 |
| 504 · Bentley Comes Through | 59,94 | 59,94 | 0,0 % | 8,05 | 7,96 | 3,73 | 16,98 | 17,49 | 0 |
| 100 · A Stealthy Approach | 59,94 | 59,94 | 0,0 % | 8,12 | 7,91 | 4,94 | 16,69 | 17,36 | 0 |
| 307 · Down Home Cooking | 59,94 | 59,94 | 0,0 % | 7,84 | 7,88 | 5,45 | 17,14 | 17,40 | 0 |
| 400 · A Perilous Ascent | 59,94 | 59,94 | 0,0 % | 7,52 | 7,16 | 3,97 | 17,11 | 17,78 | 0 |
| 200 · A Rocky Start | 59,94 | 59,94 | 0,0 % | 4,58 | 4,48 | 2,61 | 16,92 | 17,27 | 0 |

## Cambios en el motor

- [Iluminación](../../wii/engine/pairs05.inc) y [dibujo](../../wii/engine/draw.inc). Se clasifica cada luz una vez por malla. La CPU de Wii procesa pares de vértices y se salta el cálculo de una luz puntual solo cuando los dos superan estrictamente su radio de influencia. Se evita acumular brillos cuyos dos coeficientes valen cero. Se conserva el orden de las luces.
- [Caché](../../wii/engine/lighting.inc) y [GX](../../wii/engine/raster.c). Se redujeron las colisiones de la tabla de geometría. Para lotes de al menos 72 índices con datos persistentes, se envían 8 bytes de índices por vértice al FIFO en lugar de 28 bytes de atributos. GX aún tiene que leer los atributos de memoria. Se protege la reutilización de las páginas que la GPU puede estar leyendo. Los datos temporales mantienen el envío directo.
- [Sonido](../../wii/engine/roompairs.inc). Se procesan juntos los canales izquierdo y derecho de la reverberación, con el mismo orden de acumulación. Se mantienen los efectos y la frecuencia de mezcla.
- [Física](../../wii/engine/sim05.py.in). Se corrigió el tamaño de la tabla de desplazamientos del solucionador para admitir el índice final. Se retiró otro cambio que empeoraba el rendimiento en Flaming Temple of Flame.

No se recortaron polígonos, resolución, texturas, alcance de visión, niebla ni efectos de audio para obtener estas cifras.

## Comprobaciones de fidelidad

- **Cálculos por vértice.** En ocho mapas, el perfil CutColor comparó los cálculos en paralelo con la referencia escalar del port. No hubo diferencias en 4.766.724 vértices iluminados, 2.038.396 transformaciones rígidas ni 12.671.458 evaluaciones de niebla. Se descartó una variante experimental que cambiaba los colores.
- **Imagen.** Coincidieron las sumas de comprobación de los 480 cuadros de ocho mapas, 60 por mapa. Se alternaron la ruta directa de referencia y la optimizada en el mismo ejecutable, con audio y física comunes y la misma distribución de memoria. Se comparó el búfer YUV de 640 × 480 completo, incluida la interfaz, después de que GX terminara y antes de añadir la telemetría. La prueba visual usa un paso fijo de 1/30 s y queda fuera de las mediciones de rendimiento.
- **Diferencia observada.** Al comparar ejecutables distintos, se detectaron variaciones atribuidas entonces al letrero animado de Muggshot's Turf, incluso con la ruta gráfica anterior. En una comparación anterior entre SingleXR y GunFastX difirieron 34 de 65 imágenes. El ensayo posterior de [Reef](RENDIMIENTO-MARGEN.md) corrigió esa atribución para la secuencia estudiada. Falta contrastar la imagen con PS2.
- **Audio.** En GunWet coincidieron 5.341.388 lecturas PCM y 5.165.056 valores de canales estéreo. La prueba incluyó una señal sintética para activar la reverberación, con 11.836 cuadros de audio de salida no nula. Se verificaron los estados de los retardos. La señal de prueba se limita a la instrumentación.

## Método y perfiles de Cut

Los perfiles usan el reloj de la Wii emulada sin alterar su frecuencia. Se quitó el límite de velocidad de ejecución en el PC. Se mide el intervalo entre lecturas del mando, incluida la presentación. Los FPS equivalen a 1.000 dividido por el intervalo medio en ms, con techo de 59,94 por la señal NTSC. El trabajo va desde la lectura del mando hasta antes de presentar el cuadro. Incluye esperas dentro de ese tramo. El dibujo se mide entre el inicio del dibujo del mundo y la interfaz. Ninguna de esas duraciones separa la ocupación de CPU de la de GPU. P95 y pico se refieren al intervalo completo.

Se descartaron los primeros 18 cuadros y se reservaron los últimos ocho para leer los contadores. La prueba corta usa 64 cuadros por entrada y excluye tres escenas auxiliares del recuento de mapas. La larga usa 246 cuadros por entrada. Cada comparación usa muestras del mismo tamaño. Las cinco series corresponden al barrido `CutSweep`, cuatro entradas prioritarias en `CutLong`, tres adicionales en `CutStorm`, tres repeticiones en `CutEdge` y el recorrido con movimiento en `CutPier`.

Los comandos siguientes leían las mediciones locales desde `wii/`. La comprobación del presupuesto devuelve un código de salida distinto de cero si hay cuadros fuera de los 16 ms o faltan mapas.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

~~~powershell
python -B test/sweep.py BroadwayAll CutSweep
python -B test/sweep.py BroadwayLong CutLong
python -B test/sweep.py StormRef CutStorm
python -B test/sweep.py WarmEdge CutEdge
python -B test/sweep.py PierBefore CutPier
python -B test/checkpairs.py CutColor
python -B test/checkmix.py GunWet
python -B test/checkxfb.py CutClassic CutModern --frames 60
python -B test/sweep.py --budget CutSweep CutLong CutStorm CutPier CutEdge
~~~

Para repetir el recorrido, se usa la opción `--sweep --run-in` de [levels.py](../../wii/test/levels.py) y el mapa 0x107 con 246 cuadros. La referencia de ese recorrido añade `--pre-gun-graphics --pre-gun-sound --pre-gun-physics` y necesita los objetos guardados en `engine/out/preGun`. Las pruebas de imagen se compilan con `--dual --lockstep --xfb` y seleccionan `--mode classic` o `--mode metrics` del mismo ejecutable. Se probaron los mapas 107, 201, 402, 502, 306, 504, 207 y 404 en ese orden. La recompilación de la prueba de rendimiento generó un ejecutable idéntico byte por byte (PierCut y VerifyCut). Las pruebas usaron ejecutables de diagnóstico internos.

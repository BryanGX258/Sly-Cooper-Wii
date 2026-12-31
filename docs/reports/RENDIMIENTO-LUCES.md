# Iluminación de geometría móvil en Wii

> **Archivo histórico · Lamp · Iluminación.** LampActor identifica la prueba de luz sobre actores. Las discrepancias al encadenar los mapas 108 y 206 se investigaron en [Wave](RENDIMIENTO-MOVIMIENTO.md).
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

En Dolphin, The Gunboat Graveyard pasó de 42,85 a 46,99 FPS en el muelle y de 43,35 a 47,54 en la entrada. El recorrido aún exige 4,59 ms más de trabajo medio por cuadro de los que permite 1/60 s. Los 220 intervalos del muelle excedieron ese límite.

Al incluir las repeticiones de cuatro tramos, **32 de 43 mapas** cumplieron el presupuesto en todas las muestras, frente a 28 antes. Los excesos bajaron de 1.922 a 1.260 sobre 4.494 intervalos. Con el objetivo más estricto de 16 ms, lo cumplieron 32 mapas y hubo 1.626 excesos. Faltan recorridos completos y mediciones en una Wii física para evaluar la estabilidad y el margen de CPU y GPU.

## Pruebas largas

Cada fila abarca 220 intervalos tras el calentamiento. Los tiempos se expresan en ms. El trabajo se mide desde la lectura del mando hasta justo antes de presentar la imagen. El dibujo solo cubre el mundo. El percentil 95 y el pico miden el intervalo completo. La última columna cuenta los excesos de trabajo de 1/60 s.

| Escena | FPS antes | FPS Lamp | Variación | Trabajo antes | Trabajo Lamp | Dibujo | P95 | Pico | Excesos |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 107 · Muelle en movimiento | 42,85 | 46,99 | +9,7 % | 23,31 | 21,25 | 15,56 | 22,88 | 42,39 | 220 |
| 107 · The Gunboat Graveyard | 43,35 | 47,54 | +9,7 % | 23,04 | 21,00 | 15,25 | 22,05 | 26,47 | 220 |
| 502 · Burning Rubber | 50,90 | 53,17 | +4,5 % | 19,40 | 18,53 | 12,80 | 21,48 | 43,82 | 158 |
| 201 · Muggshot's Turf | 53,97 | 55,88 | +3,5 % | 18,41 | 17,32 | 10,46 | 21,20 | 27,08 | 128 |
| 108 · The Eye of the Storm | 57,18 | 59,33 | +3,8 % | 17,45 | 16,63 | 12,75 | 17,62 | 21,73 | 107 |
| 207 · Back Alley Heist | 54,64 | 59,49 | +8,9 % | 18,27 | 16,77 | 13,05 | 17,38 | 19,51 | 150 |
| 402 · Flaming Temple of Flame | 57,09 | 59,69 | +4,6 % | 17,48 | 16,61 | 12,58 | 17,48 | 17,91 | 112 |
| 206 · Straight to the Top | 58,98 | 59,94 | +1,6 % | 16,58 | 14,96 | 11,19 | 16,69 | 19,01 | 3 |
| 404 · The King of the Hill | 58,58 | 59,94 | +2,3 % | 12,86 | 11,24 | 9,20 | 16,69 | 17,74 | 1 |

En el muelle, el tiempo medio de dibujo pasó de 17,43 a 15,56 ms y el P95 del intervalo de 25,26 a 22,88 ms. Se simuló avance y dos secuencias de doble salto desde el cuadro 24. Con el reloj normal del juego, la distancia alcanzada puede variar al cambiar el rendimiento.

## Coste de la iluminación

Perfil por fase (`LampPost-lights.csv`) con el mismo contador en ambas ejecuciones. La selección incluye preparar la lista por vista, evaluar límites y calcular las luces de actores. El coste por vértice incluye colorear la malla y aplicar la niebla en ese paso. Cada columna es una mediana en ms. Para el total se suman las dos fases de cada cuadro antes de calcular la mediana.

| Escena | Cuadros comunes | Selección antes | Lamp | Vértices antes | Lamp | Total antes | Lamp | Ahorro |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 107 · The Gunboat Graveyard | 22 | 1,891 | 0,664 | 4,561 | 3,982 | 6,514 | 4,670 | 28,3 % |
| 201 · Muggshot's Turf | 39 | 1,773 | 0,551 | 1,312 | 1,166 | 3,130 | 1,713 | 45,3 % |
| 207 · Back Alley Heist | 36 | 2,545 | 0,793 | 1,435 | 1,370 | 4,023 | 2,190 | 45,6 % |
| 402 · Flaming Temple of Flame | 38 | 1,141 | 0,249 | 1,012 | 0,842 | 2,160 | 1,090 | 49,5 % |
| 404 · The King of the Hill | 38 | 2,828 | 0,631 | 1,875 | 1,759 | 4,731 | 2,391 | 49,5 % |
| 502 · Burning Rubber | 40 | 0,526 | 0,146 | 1,228 | 1,137 | 1,756 | 1,281 | 27,1 % |

Se emparejó el número de cuadro disponible en ambas capturas desde el 18. El reloj del juego sigue activo y el estado de la simulación puede variar. Los contadores añaden coste. Las cifras de FPS proceden de las pruebas independientes sin ese perfil.

## Qué cambió en el motor

- [Selección de luces](../../wii/engine/draw.inc). Después de actualizar la vista y las luces móviles, el motor prepara las posiciones, direcciones normalizadas, radios y tipos en el orden original. Conserva la separación entre luces estáticas y dinámicas, el cálculo en el espacio local del actor y la luz propia del transmisor. La lista temporal reserva 12 KiB para hasta dos grupos de 256 registros.
- [Piezas de cada actor](../../wii/engine/draw.inc). Las piezas que comparten centro y matriz pueden usar la misma lista de luces locales dentro de una llamada de dibujo. Se invalida ante otra consulta y al comenzar un objeto. Cada vértice sigue usando su propia normal y sus pesos de animación.
- [Transformación](../../wii/engine/rigidpairs.inc) e [iluminación en Broadway](../../wii/engine/pairs05.inc). Las normales de dos vértices rígidos ya llegan agrupadas por componente. Si los coeficientes permiten calcular solo tonos medios o solo brillo en la última luz, se omiten las operaciones cuyo aporte es cero. Se mantienen la atenuación, las dos iteraciones de raíz recíproca, el orden de acumulación y el camino general para otros materiales y proyectores.
- [Color y niebla](../../wii/engine/lighting.inc). La caché comprueba si todos los vértices comparten RGBA y recalcula los factores de opacidad y oscurecimiento del cuadro actual. Si ambos vértices están antes del inicio de la niebla, se usa cero. Una página con niebla uniforme solo evita la reescritura si coincide el byte ya almacenado. Se conservan las marcas pendientes de envío a GX.

Se mantuvieron el número y orden de triángulos, texturas, sombras, resolución, animación, física, audio y frecuencia de la CPU emulada. El [análisis de arquitectura](ARQUITECTURA-WII.md) y las [mediciones anteriores](RENDIMIENTO-GX.md) documentan la base del port.

## Control de estabilidad

En la batería principal, 32 de 43 mapas cumplieron el presupuesto frente a 29 antes. Se registraron 1.203 excesos en 3.614 intervalos, frente a 1.820. El resumen de los 43 mapas (`LampSummary.csv`) incluye las medias de entrada de los 38 intervalos del barrido corto, y acumula las infracciones del barrido y las pruebas largas comunes. Las últimas cuatro columnas suman también las repeticiones. Se excluyen tres escenas auxiliares. La salida NTSC de 640 × 480 entrelazada limita la presentación a unos 59,94 Hz. El umbral interno contabiliza cada cuadro con más de 1.012.500 ciclos del reloj base, equivalentes a 1/60 s.

| Mapa aún fuera de presupuesto | Muestras | Excesos antes | Lamp | Más de 16 ms Lamp |
| `---` | `---`: | `---`: | `---`: | `---`: |
| 107 · The Gunboat Graveyard | 478 | 478 | 478 | 478 |
| 207 · Back Alley Heist | 258 | 239 | 178 | 254 |
| 502 · Burning Rubber | 258 | 186 | 175 | 205 |
| 201 · Muggshot's Turf | 258 | 176 | 129 | 169 |
| 402 · Flaming Temple of Flame | 258 | 230 | 125 | 213 |
| 108 · The Eye of the Storm | 258 | 221 | 109 | 193 |
| 305 · Descent into Danger | 38 | 1 | 1 | 1 |
| 306 · A Ghastly Voyage | 38 | 1 | 1 | 1 |
| 506 · Sinking Peril | 38 | 0 | 1 | 1 |
| 206 · Straight to the Top | 258 | 169 | 4 | 14 |
| 404 · The King of the Hill | 258 | 104 | 2 | 5 |

Cuatro entradas dejaron de superar 1/60 s en la batería principal. Fueron 204 · At the Dog Track, 406 · Duel by the Dragon, 503 · A Daring Rescue, 505 · A Temporary Truce. En 506 · Sinking Peril apareció un exceso. El único aumento de trabajo medio en el barrido fue 403 · The Unseen Foe (+0,226 ms). En esa entrada, el dibujo bajó de 9,01 a 8,09 ms. Hay variación en las otras fases del cuadro.

## Repetición de los tramos con picos

Se probaron otras 220 muestras por escena en los dos ejecutables. Se separan de la batería principal para preservar la comparación con los resultados históricos.

| Mapa | Trabajo antes | Trabajo Lamp | Dibujo antes | Dibujo Lamp | Excesos antes | Lamp |
| `---` | `---`: | `---`: | `---`: | `---`: | `---`: | `---`: |
| 305 · Descent into Danger | 11,69 | 10,85 | 9,06 | 8,14 | 1 | 1 |
| 306 · A Ghastly Voyage | 14,42 | 13,29 | 9,50 | 8,40 | 9 | 2 |
| 403 · The Unseen Foe | 12,19 | 11,21 | 9,37 | 8,31 | 0 | 0 |
| 506 · Sinking Peril | 16,09 | 15,33 | 11,17 | 10,44 | 92 | 54 |

Al añadir estos controles, 32 de los 43 mapas cumplieron el presupuesto en todas sus muestras. Los excesos pasaron de 1922 a 1260 sobre 4494 intervalos. Con un presupuesto de trabajo de 16 ms, 32 mapas pasaron y hubo 1626 excesos.

## Control visual y numérico

- Con [checkpairs.py](../../wii/test/checkpairs.py), el barrido de 32 cuadros por entrada comprobó 10.392.976 vértices iluminados, 2.704.258 transformaciones rígidas y 18.214.588 valores de niebla. No se detectaron desviaciones en color, brillo, normales, posiciones, UV, cajas de límites ni en la selección, orden o parámetros de las luces. Se cotejó la selección con [el algoritmo previo](../../wii/test/light_reference.inc).
- Con [checkxfb.py](../../wii/test/checkxfb.py) coincidieron las sumas de comprobación de los 192 cuadros del muelle en movimiento, incluida la interfaz. En la secuencia de diez mapas coincidieron 491 de 600 cuadros. Coincidieron los 60 de cada uno de los ocho primeros mapas, incluidos 107, 201, 402, 502, 306, 504, 207 y 404. Las diferencias afectaron a 60 de 60 cuadros en 108 y 49 de 60 en 206. Se observaron cambios en las poses y en las partículas al comparar las capturas. Los controles visuales usan un paso de 1/30 s y leen el búfer YUV completo antes de superponer los datos de prueba.
- En una ejecución separada cargando solo 108 y 206, coincidieron los 120 cuadros completos. Al repetir los diez mapas con paso fijo y con los dos cálculos dentro de cada cuadro, coincidieron 6.323.010 vértices iluminados, 2.132.966 transformaciones rígidas y 13.075.678 valores de niebla. La discrepancia de la secuencia larga sigue bajo investigación.
- Se repitió la secuencia con `--inputs` para registrar la matriz de cámara y la secuencia de matrices de modelo antes de seleccionar las luces. Se reprodujeron las 109 diferencias de imagen. En 108 se pudieron cotejar los datos de entrada de 40 cuadros y en 206 los de 44. En los 84 la cámara coincidió y las matrices de modelo ya diferían. La cantidad de piezas también cambió en nueve. La captura de matrices no cubre todos los cuadros del búfer de imagen. Sigue pendiente determinar por qué cambian los modelos al encadenar los niveles.

El control mide equivalencia con el cálculo escalar del port sobre el mismo estado de juego. Se usó la misma distribución de código y memoria para ambos modos. La velocidad se midió por separado. La variación del letrero de Muggshot's Turf entre binarios distintos documentada en el [informe anterior](RENDIMIENTO-GX.md) sigue pendiente de una comparación directa con PS2. Tampoco se ha jugado toda la campaña de principio a fin.

## Procedimiento y perfiles de Lamp

La compilación interna de referencia con el objeto de `engine/out/preLamp` coincide byte a byte con Cove36. La segunda compilación del candidato coincide con LampActor. En [levels.py](../../wii/test/levels.py) se usa `--sweep` para tiempos, con `--run-in` en el muelle. Para el perfil se usa `--pipeline --lamp-cost`. En ambas modalidades, `--lamp-reference` selecciona la base anterior. Las pruebas visuales usan `--dual --lockstep --xfb` con los modos scalar y metrics de [check_levels.py](../../wii/test/check_levels.py). El muelle además usa `--run-in`. El modo `--pairs` comprueba cada par contra la referencia en el mismo cuadro. Las ejecuciones en Dolphin son sucesivas y usan la tarjeta virtual de pruebas.

Estas órdenes leían los perfiles internos desde `wii/`. Las comparaciones de imagen devuelven un código de error si encuentran diferencias. El último comando hace lo mismo si quedan mapas fuera del presupuesto.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

~~~powershell
python -B test/sweep.py CoveLong LampLong
python -B test/sweep.py CovePier LampPier
python -B test/sweep.py CoveExtra LampExtra
python -B test/sweep.py CoveSweep LampSweep
python -B test/sweep.py LampRiskBase LampRisk
python -B test/pipeline.py --compare-lamps LampBefore LampPost
python -B test/checkpairs.py LampActorQA
python -B test/checkpairs.py LampFullQA
python -B test/checkpairs.py LampLockedQA
python -B test/checkxfb.py LampTwoRef LampTwoX --frames 60
python -B test/checkxfb.py LampRefX LampTestX --frames 60
python -B test/checkxfb.py LampCameraRef LampCameraX --frames 60 --inputs
python -B test/checkxfb.py LampPierRef LampPierX --frames 192
python -B test/sweep.py --budget60 LampSweep LampLong LampExtra LampPier LampRisk
~~~

Los nombres de las series distinguen las entradas principales (`LampLong`), los mapas adicionales (`LampExtra`), el muelle (`LampPier`), el barrido (`LampSweep`) y la repetición de tramos con picos (`LampRisk`).

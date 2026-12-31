# Wii · El muelle de The Gunboat Graveyard

**La versión 6 (0.6) sigue pendiente.** En la prueba de Dolphin con sincronización, 39 de 43 mapas completaron todo el trabajo medido dentro de 16,67 ms. Hubo **394 de 4.494 intervalos con exceso de trabajo** frente a 484 en la [medición anterior](../reports/RENDIMIENTO-MARGEN.md). Con el umbral de 16 ms, cumplieron 38 mapas y se contaron 521 excesos, frente a 585 antes.

En la prueba sin espera de vídeo, **38 de los 43 mapas promediaron 75 FPS o más**. De ellos, 33 terminaron todas sus muestras en 13,33 ms o menos. En el conjunto de mapas, 1.586 cuadros excedieron los 13,33 ms. Quedan por debajo de la media solicitada The Gunboat Graveyard, The Eye of the Storm, Back Alley Heist, Flaming Temple of Flame, Burning Rubber.

## El muelle con avance y doble salto

| Medición | Anterior | Actual |
| --- | ---: | ---: |
| FPS con sincronización | 56,32 | 57,76 |
| Trabajo medio en ms | 17,72 | 17,23 |
| Dibujo medio en ms | 12,93 | 12,78 |
| Percentil 95 del intervalo en ms | 18,59 | 18,14 |
| Peor intervalo en ms | 38,83 | 19,44 |
| Cuadros sobre 16,67 ms de trabajo, de 220 | 190 | 164 |
| FPS sin espera de vídeo | 56,35 | 58,06 |
| Peor intervalo sin espera en ms | 38,93 | 19,35 |

El peor intervalo bajó un 49,9 %. Para promediar 75 FPS en el muelle faltan 3,89 ms por cuadro en la prueba de capacidad. El dibujo del mundo sigue siendo el coste dominante.

## Mediciones por mapa

El [CSV de los 43 mapas](raw/FoamSummary.csv) incluye los totales de trabajo, los de capacidad sin espera y las muestras fuera de plazo. Aquí se muestran los mapas que quedaron por debajo del objetivo de media o tuvieron picos de trabajo con sincronización en cualquiera de las dos baterías. Las columnas de FPS, duración media, máximo e intervalos sobre 13,33 ms proceden de la prueba sin espera. Solo la última columna cuenta los excesos de trabajo con sincronización.

| Mapa | Muestras | FPS antes | FPS ahora | Media ms | Máximo ms | Sobre 13,33 ms | Sobre 16,67 ms antes → ahora |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 107 · The Gunboat Graveyard | 478 | 56,91 | 58,37 | 17,13 | 19,35 | 478 | 411 → 349 |
| 502 · Burning Rubber | 258 | 67,24 | 69,34 | 14,42 | 19,92 | 197 | 69 → 43 |
| 207 · Back Alley Heist | 258 | 67,82 | 69,42 | 14,41 | 15,03 | 258 | 0 → 0 |
| 402 · Flaming Temple of Flame | 258 | 67,96 | 71,41 | 14,00 | 14,97 | 220 | 0 → 0 |
| 108 · The Eye of the Storm | 258 | 73,05 | 74,21 | 13,48 | 14,91 | 161 | 0 → 0 |
| 201 · Muggshot's Turf | 258 | 71,97 | 76,07 | 13,15 | 19,71 | 140 | 1 → 1 |
| 506 · Sinking Peril | 258 | 77,51 | 81,83 | 12,22 | 16,56 | 83 | 3 → 1 |

## Detalle de los tramos largos

Los 220 intervalos de cada fila proceden de una entrada o de un recorrido concreto. La primera mitad de la tabla recoge la prueba con sincronización. Las últimas cuatro columnas proceden del ensayo sin espera. El P95 corresponde al percentil 95.

| Tramo | FPS antes | FPS ahora | Trabajo ms | Sobre 16,67 ms antes → ahora | FPS sin espera | Media ms | P95 ms | Sobre 13,33 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 107 · Muelle en movimiento | 56,32 | 57,76 | 17,23 | 190 → 164 | 58,06 | 17,22 | 18,21 | 220 |
| 107 · The Gunboat Graveyard | 56,91 | 58,16 | 17,12 | 192 → 166 | 58,37 | 17,13 | 17,86 | 220 |
| 502 · Burning Rubber | 58,76 | 59,37 | 14,74 | 69 → 43 | 68,62 | 14,57 | 17,16 | 174 |
| 207 · Back Alley Heist | 59,94 | 59,94 | 14,35 | 0 → 0 | 69,48 | 14,39 | 14,78 | 220 |
| 402 · Flaming Temple of Flame | 59,94 | 59,94 | 13,98 | 0 → 0 | 71,25 | 14,04 | 14,78 | 190 |
| 108 · The Eye of the Storm | 59,94 | 59,94 | 13,45 | 0 → 0 | 73,88 | 13,54 | 14,33 | 140 |
| 201 · Muggshot's Turf | 59,94 | 59,94 | 13,13 | 1 → 1 | 76,03 | 13,15 | 14,94 | 122 |
| 506 · Sinking Peril | 59,94 | 59,94 | 12,54 | 3 → 1 | 79,71 | 12,55 | 15,83 | 83 |

## Qué cambió y cómo se verificó

- En el muelle, el [registro de reservas de memoria](../../wii/test/heapscan.py) del diagnóstico SurfHeap identificó 1.859.088 bytes de audio PCM solicitados por el cargador de voces en pleno recorrido. Coinciden con la voz española VAG_01EF_004398.wav sin la cabecera. En SurfVoice la lectura grande ya se había hecho durante la transición. El trabajo en el cuadro 90 del recorrido con sincronización pasó de unos 38,8 a 17,7 ms. En las capturas disponibles el nuevo máximo de trabajo se observa cerca del cuadro 132. Los máximos de intervalo de la tabla proceden del contador completo del motor.
- El [lector de voces](../../wii/engine/dialogue.inc.in) reserva una entrada opcional para un WAV de 1.500.000 a 2.097.152 bytes. La extracción actual aporta tres candidatos. El motor resuelve idioma y nivel, conserva las comprobaciones de generación y ruta, entrega el búfer una vez y lo libera al salir. Si la reserva de memoria o la lectura no son posibles, sigue disponible la carga normal. La transición puede tardar más y el búfer ocupa espacio antes de que se necesite. La orden de reproducir se mantiene en el flujo normal.
- En los [bancos de efectos](../../wii/engine/audio_port.py.in) se conservan hasta 20 entradas, con un límite conjunto de 1.409 KiB de PCM entre el banco compartido y los de episodio. Los bucles con predictor dependiente se admiten en el banco común solo cuando converge el estado al repetir una vez. En el resto de los casos sigue disponible el descodificador completo. La cola se reutiliza únicamente si el predictor ya es independiente del historial o si los dos valores del historial coinciden con los del mismo bloque de la vuelta anterior. Tras los sonidos largos se eligen hasta dos efectos medianos por carga según número de muestras y referencias.
- La [caché de vértices](../../wii/engine/lighting.inc) permite reutilizar el color y la posición de superficies rígidas [sin iluminación](../../wii/engine/draw.inc). Distingue los materiales iluminados y conserva la actualización de UV, niebla y opacidad. Se excluyen la deformación, los esqueletos, los contextos de transmisor, los volúmenes y los materiales de tres texturas incompletos. Se amplió el uso del [cálculo de niebla por pares](../../wii/engine/pairs05.inc) cuando la distancia mínima cae dentro de la zona sin niebla. Cuando dos instancias piden valores diferentes en el mismo cuadro, la segunda puede usar la página temporal o el envío directo a GX sin tocar datos en uso. Las matrices de la caché se comparan por sus 16 palabras completas, incluidos los ceros con signo. Una variante de descarte por planos probada en SurfClip se retiró al no obtener una mejora consistente.
- En [colisiones](../../wii/engine/bsp_port.py.in) y [cámara](../../wii/engine/sim05.py.in), se evita borrar tablas enteras que se rellenan por contacto, se amplían los índices para cubrir todos los contactos admitidos y se conserva espacio temporal para recorridos sucesivos. El recorrido de cortes del árbol puede crecer si supera la pila local. Los grupos de más de 64 restricciones usan una reserva temporal propia. Los umbrales de salto y contacto se mantienen. El [compilador](../../wii/engine/make.py) aplica optimización de velocidad también a sonido, textura GX y asignación de memoria.

## El problema de las instancias repetidas

En la primera prueba de la nueva caché, Burning Rubber empeoró. Pasó de 58,76 a 56,82 FPS con sincronización y Sinking Peril pasó de 3 a 24 cuadros fuera de 16,67 ms. El perfil [sin reutilizar los colores planos](raw/SurfWatchLit-vs-SurfWatch-windows.csv) ayudó a distinguir las esperas de GX de un posible agotamiento de la caché. Los datos se recogieron con --pipeline --cache-watch, añadiendo --lit-only para el control. La caché tenía espacio. El aumento de espera coincidía con varios usos de la misma geometría en un cuadro.

La segunda instancia necesitaba modificar datos que la GPU todavía podía estar leyendo. El motor esperaba a que GX terminara. Ahora la segunda instancia puede usar el espacio temporal ya disponible, manteniendo la primera copia intacta. Se conserva la espera de seguridad para las demás escrituras que la requieren.

| Mapa y ventana | Capturas coincidentes | Espera de GX antes del arreglo | Después | Dibujo antes | Después |
| --- | ---: | ---: | ---: | ---: | ---: |
| Burning Rubber, 194–215 | 17 | 2.433 µs | 12 µs | 14,25 ms | 11,79 ms |
| Sinking Peril, 172–193 | 19 | 2.202 µs | 30 µs | 12,13 ms | 9,39 ms |

Los tiempos de esta tabla son medias de [capturas emparejadas](raw/SurfWatch-vs-FoamWatch-windows.csv) del diagnóstico intermedio y el corregido. La espera incluye la copia a pantalla. El perfilador introduce trabajo adicional, de modo que las cifras de FPS se toman exclusivamente de las otras dos baterías. Los intervalos ordinarios también se pueden consultar para [los cuatro mapas principales](raw/ReefLong-vs-FoamLong-windows.csv), [el muelle](raw/ReefPier-vs-FoamPier-windows.csv) y [Sinking Peril](raw/ReefRisk-vs-FoamRisk-windows.csv).

## Audio y fidelidad de imagen

El [control de la voz](../../wii/test/checkdialogue.py) comprobó el formato y los 1.859.088 bytes frente a la lectura habitual. En esa ejecución la transferencia se detectó en el cuadro 92 y la creación e inicio de la voz en el 93. En la [mezcla de Dolphin](../../wii/test/pier_audio.py), la correlación del primer segundo de la pista con el recorrido fue 0,953 frente a 0,956 antes y 0,037 en el control sin avance. La correlación confirma la presencia de la voz. La comparación exacta del PCM se hizo antes de la mezcla.

En el diagnóstico de efectos se comprobaron 56 descodificaciones, 1.599.724 muestras, 20 bucles y 13 lecturas de caché sin diferencias en los búferes ni en los parámetros de bucle. En la prueba de envolventes se compararon 1.622 actualizaciones reales de efectos y 1.994 de música, más 4.096 casos sintéticos por grupo, sin divergencias. Los diagnósticos de sonido usaron el mismo código de audio antes del último ajuste de geometría.

Con el reloj del juego fijo, las rutas de referencia y optimizada de la compilación actual dieron la misma huella de imagen en **600 de 600 cuadros** de diez escenas. Frente al port previo coincidieron 192 de 192 cuadros del muelle y 264 de 264 entre Burning Rubber y Sinking Peril. En el conjunto de diez escenas coincidieron 599 de 600 frente al port previo. En el cuadro 59 de The Eye of the Storm (0x108) cambió también la huella de las matrices de modelo. La diferencia queda abierta. No se encontró una imagen distinta con las mismas entradas registradas en ese conjunto.

## Alcance y reproducción

Los ensayos usan Dolphin, los recursos locales de la edición PAL de PS2 y la salida del port NTSC 480i de 640 × 480. Se mantienen la resolución, los triángulos, las luces y las sombras. La imagen del port anterior sirve como referencia para detectar regresiones. No se ha comparado cada cuadro con una captura de PS2 ni se ha recorrido la campaña completa. Tampoco se ha medido el margen de CPU o GPU en una Wii física.

En cada batería se miden 38 intervalos de cada uno de los 43 mapas tras excluir tres escenas auxiliares. Se suman 220 intervalos en 12 mapas y otros 220 en el muelle. Quedan fuera los 18 cuadros iniciales y los ocho finales de cada lectura. Las medias combinadas dividen el total de cuadros por la duración acumulada. Las pruebas usan los mismos mandos y el reloj del juego. La posición de la cámara, los vehículos y los instantes de activación pueden variar si cambia el tiempo transcurrido.

La salida con sincronización tiene una cadencia de unos 59,94 campos por segundo. Se cuentan los cuadros que consumen más de 16,67 ms desde la lectura de entrada hasta antes de presentar, sin confundirlos con el tiempo del intervalo completo. La prueba de [capacidad](../../wii/test/capacity.py) omite la espera vertical y conserva la copia y la espera a que GX termine. Una media de 75 FPS equivale a 13,33 ms por cuadro. No garantiza que todos los cuadros de un recorrido respeten los 16,67 ms.

| Tramo | Cuadros por escena | Sincronización | Sin espera |
| --- | ---: | --- | --- |
| Catálogo | 64 | [Sweep](raw/FoamSweep-sweep.csv) | [CapSweep](raw/FoamCapSweep-capacity.csv) |
| 107, 201, 402, 502 | 246 | [Long](raw/FoamLong-sweep.csv) | [CapLong](raw/FoamCapLong-capacity.csv) |
| 207, 404, 108, 206 | 246 | [Extra](raw/FoamExtra-sweep.csv) | [CapExtra](raw/FoamCapExtra-capacity.csv) |
| 506, 403, 305, 306 | 246 | [Risk](raw/FoamRisk-sweep.csv) | [CapRisk](raw/FoamCapRisk-capacity.csv) |
| Muelle con avance y dos secuencias de doble salto | 246 | [Pier](raw/FoamPier-sweep.csv) | [CapPier](raw/FoamCapPier-capacity.csv) |

Se usaron compilaciones internas de [levels.py](../../wii/test/levels.py) con --sweep, añadiendo --run-in en el muelle y --capacity en la batería sin espera. El modo de reloj fijo se reserva para comparar imágenes. El control de imágenes entre ReefSceneB y FoamSceneB devuelve un error por la diferencia del cuadro 59. Los dos últimos controles devuelven un error mientras falten mapas por cumplir los objetivos. Para comprobar las cifras con los CSV públicos, ejecuta `python -B tools/check_performance.py` en la raíz del repositorio. Los siguientes comandos corresponden al laboratorio de desarrollo. Se ejecutan desde la carpeta privada `wii` y requieren capturas y perfiles locales de las pruebas indicadas. Los volcados completos de vídeo y audio quedan fuera de Git.

~~~powershell
python -B test/pier_audio.py FoamLong ReefPier FoamPier
python -B test/checkdialogue.py SurfDialog --pier
python -B test/checkadpcm.py SurfEffects --require-cache
python -B test/checkenvelope.py SurfEnv
python -B test/checkpairs.py FoamShape --rig
python -B test/checkxfb.py FoamSceneA FoamSceneB --frames 60 --inputs
python -B test/checkxfb.py ReefCarsB FoamCarsB --frames 132
python -B test/checkxfb.py ReefPierB FoamPierB --frames 192
python -B test/checkxfb.py ReefSceneB FoamSceneB --frames 60 --inputs
python -B test/sweep.py --budget60 FoamSweep FoamLong FoamExtra FoamRisk FoamPier
python -B test/headroom.py Reef Foam FoamCap --require75
~~~

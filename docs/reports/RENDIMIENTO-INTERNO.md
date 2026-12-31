# Sly Raccoon en Wii · Rendimiento interno

> **Archivo histórico · Broadway · Mezcla y retratos.** BroadwayAll y BroadwayLong identifican los perfiles del primer barrido posterior a P2. Broadway es también el nombre de la CPU de Wii.
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

Se probaron las entradas de los 43 mapas en Dolphin con la salida NTSC 480i, 640 × 480. Los resultados comparan la carga de Broadway con la prueba P2. Para demostrar fidelidad 1:1 falta comparar con la PS2 original. También falta recorrer la campaña completa y medir la carga y el margen en una Wii física.

## Resultados de las 43 entradas

| Indicador en 38 intervalos por mapa | Prueba 2 | Broadway |
| --- | ---: | ---: |
| Mapas con media ≥59 FPS | 16 | 31 |
| Mapas con media ≥59,9 FPS | 15 | 28 |
| Mapas con todos los tiempos de trabajo ≤16 ms | 9 | 21 |
| Cuadros con trabajo superior a 16 ms sobre 1.634 | 991 | 618 |
| Tiempo medio de trabajo | 17,44 ms | 14,51 ms |
| Mayor intervalo registrado | 176,56 ms | 30,38 ms |

El tiempo medio de trabajo bajó en cada uno de los 43 mapas. Diez de las 31 entradas que promediaron al menos 59 FPS todavía superaron los 16 ms de trabajo en algún cuadro. En *The Dread Swamp Path* la media pasó de 59,94 a 59,91 FPS y el pico de 19,24 a 17,01 ms.

## Cuatro mapas pesados, 220 intervalos por mapa

| Mapa | FPS P2 | FPS Broadway | Variación | Trabajo medio (ms) | P95 (ms) | Pico P2 (ms) | Pico Broadway (ms) | Trabajo >16 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 107 · The Gunboat Graveyard | 27,3 | 36,9 | 35,2 % | 27,1 | 28,7 | 44,6 | 33,0 | 220 |
| 201 · Muggshot's Turf | 38,5 | 46,6 | 21,0 % | 21,4 | 26,1 | 162,2 | 32,7 | 219 |
| 402 · Flaming Temple of Flame | 38,8 | 48,0 | 23,8 % | 20,8 | 22,1 | 34,9 | 23,9 | 220 |
| 502 · Burning Rubber | 35,2 | 42,3 | 20,0 % | 23,6 | 27,3 | 157,9 | 47,8 | 220 |

En *The Gunboat Graveyard*, el dibujo del mundo consumió 21,10 ms de los 27,07 ms de trabajo medio. Es la primera zona para optimizar la transformación y la iluminación de geometría móvil. *Burning Rubber* tuvo el intervalo más largo de esta prueba.

## Cambios verificados

- La carga de PCM16 lee bloques de 32 KiB directamente sobre el búfer final y convierte el orden de los bytes. Se mantiene el lector general para formatos diferentes. La comprobación local recorrió 1.412 WAV y comparó 1.038.805.160 bytes.
- La mezcla agrupa tramos continuos, mantiene los límites de bucle y conserva las llamadas de audio. La prueba en PC verificó 17.280 casos y 90.880 pasadas. La prueba de Broadway en Dolphin comparó 10.441.472 lecturas y 4.816.896 valores estéreo con el cálculo escalar. No se detectaron diferencias en esos valores. Las [instrucciones paired single](https://wiibrew.org/wiki/Paired_single) permiten procesar ambos canales juntos.
- La copia de profundidad de los retratos se alinea a bloques de GX. Se usaron 5.406.720 bytes por 264 copias frente a 81.100.800 bytes a pantalla completa. El ahorro del 93,3 % corresponde exclusivamente a esas transferencias. Véanse las [funciones de GX en libogc](https://github.com/devkitPro/libogc/blob/master/gc/ogc/gx.h).
- La vía de dibujo retenida mantiene los objetos de renderizado y rasterizado de P2. Coincidieron las sumas de comprobación de 480 cuadros completos frente a P2, incluidos los retratos y la interfaz. Se comparó el búfer XFB antes del entrelazado, con el reloj de simulación fijo únicamente en esta prueba. Los mapas fueron 107, 201, 402, 502, 306, 504, 207 y 404.
- Se descartó una ruta experimental de lectura de vértices por índices. En el mapa 201 aparecieron diferencias en 28 cuadros, atribuidas entonces al letrero. Los resultados de ese ensayo quedaron fuera de las tablas. La investigación posterior de [Reef](RENDIMIENTO-MARGEN.md) identificó un problema en la medición del ancho del texto de la brújula.

## Entradas por mapa, de menor a mayor media de FPS

| Mapa | FPS P2 | FPS Broadway | Variación | Trabajo medio (ms) | P95 (ms) | Pico P2 (ms) | Pico Broadway (ms) | Trabajo >16 ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 107 · The Gunboat Graveyard | 28,8 | 37,9 | 31,7 % | 26,4 | 28,0 | 39,6 | 28,2 | 38 |
| 207 · Back Alley Heist | 42,5 | 46,5 | 9,5 % | 21,5 | 21,8 | 26,6 | 22,9 | 38 |
| 402 · Flaming Temple of Flame | 35,7 | 46,8 | 31,3 % | 21,3 | 22,2 | 33,7 | 22,3 | 38 |
| 201 · Muggshot's Turf | 31,9 | 47,7 | 49,5 % | 20,9 | 24,2 | 165,8 | 25,7 | 38 |
| 502 · Burning Rubber | 42,9 | 48,1 | 12,0 % | 20,8 | 21,8 | 27,2 | 22,0 | 38 |
| 404 · The King of the Hill | 46,2 | 49,0 | 5,9 % | 20,4 | 21,2 | 23,3 | 21,4 | 38 |
| 206 · Straight to the Top | 46,0 | 52,2 | 13,6 % | 19,1 | 19,9 | 26,2 | 20,5 | 38 |
| 108 · The Eye of the Storm | 45,3 | 54,3 | 19,9 % | 18,4 | 18,8 | 27,4 | 18,8 | 38 |
| 505 · A Temporary Truce | 44,6 | 54,5 | 22,0 % | 18,0 | 19,8 | 30,1 | 19,8 | 30 |
| 204 · At the Dog Track | 50,1 | 54,5 | 8,6 % | 18,3 | 18,8 | 21,3 | 18,9 | 38 |
| 503 · A Daring Rescue | 46,6 | 54,8 | 17,5 % | 18,2 | 18,9 | 25,5 | 18,9 | 38 |
| 203 · Murray's Big Gamble | 55,9 | 58,6 | 4,9 % | 17,0 | 17,6 | 19,3 | 18,0 | 36 |
| 302 · The Lair of the Beast | 51,3 | 59,3 | 15,7 % | 16,8 | 17,3 | 20,5 | 17,3 | 36 |
| 500 · A Hazardous Path | 56,2 | 59,8 | 6,4 % | 16,6 | 17,1 | 19,9 | 17,8 | 33 |
| 306 · A Ghastly Voyage | 46,6 | 59,9 | 28,5 % | 16,0 | 17,2 | 176,6 | 23,5 | 21 |
| 300 · The Dread Swamp Path | 59,9 | 59,9 | -0,1 % | 11,5 | 16,8 | 19,2 | 17,0 | 0 |
| 100 · A Stealthy Approach | 59,9 | 59,9 | -0,0 % | 8,1 | 16,9 | 19,9 | 17,6 | 0 |
| 102 · High Class Heist | 59,9 | 59,9 | -0,0 % | 10,7 | 16,7 | 19,3 | 17,6 | 0 |
| 403 · The Unseen Foe | 53,9 | 59,9 | 11,2 % | 14,4 | 17,2 | 20,0 | 17,6 | 0 |
| 406 · Duel by the Dragon | 50,0 | 59,9 | 20,0 % | 16,5 | 18,0 | 22,1 | 18,3 | 31 |
| 408 · Flame Fu! | 58,2 | 59,9 | 2,9 % | 12,7 | 17,3 | 23,5 | 17,7 | 0 |
| 101 · Prowling the Grounds | 59,9 | 59,9 | 0,0 % | 13,9 | 17,4 | 17,8 | 17,8 | 0 |
| 103 · Into the Machine | 59,9 | 59,9 | 0,0 % | 13,7 | 17,3 | 19,8 | 17,8 | 0 |
| 104 · A Cunning Disguise | 59,9 | 59,9 | 0,0 % | 10,3 | 17,2 | 23,6 | 18,4 | 0 |
| 105 · The Fire Down Below | 59,9 | 59,9 | 0,0 % | 11,9 | 16,8 | 19,3 | 17,0 | 0 |
| 106 · Treasure in the Depths | 59,9 | 59,9 | 0,0 % | 4,8 | 16,9 | 19,6 | 17,2 | 0 |
| 200 · A Rocky Start | 59,9 | 59,9 | 0,0 % | 4,6 | 17,0 | 20,0 | 17,4 | 0 |
| 202 · Boneyard Casino | 59,9 | 59,9 | 0,0 % | 11,6 | 16,7 | 19,4 | 17,3 | 0 |
| 205 · Two to Tango | 59,8 | 59,9 | 0,3 % | 12,2 | 16,7 | 19,5 | 17,3 | 0 |
| 208 · Last Call | 59,9 | 59,9 | 0,0 % | 12,9 | 16,7 | 21,1 | 17,2 | 0 |
| 301 · The Swamp's Dark Center | 51,1 | 59,9 | 17,3 % | 16,1 | 16,8 | 20,6 | 17,0 | 25 |
| 303 · A Grave Undertaking | 56,4 | 59,9 | 6,2 % | 14,4 | 16,9 | 20,4 | 17,7 | 1 |
| 304 · Piranha Lake | 57,4 | 59,9 | 4,5 % | 15,0 | 16,7 | 20,0 | 17,5 | 2 |
| 305 · Descent into Danger | 58,6 | 59,9 | 2,2 % | 12,1 | 17,6 | 32,3 | 30,4 | 1 |
| 307 · Down Home Cooking | 59,9 | 59,9 | 0,0 % | 7,8 | 16,8 | 21,0 | 17,2 | 0 |
| 308 · A Deadly Dance | 55,7 | 59,9 | 7,6 % | 15,7 | 16,7 | 22,4 | 17,6 | 13 |
| 400 · A Perilous Ascent | 59,9 | 59,9 | 0,0 % | 7,5 | 16,9 | 21,9 | 17,4 | 0 |
| 401 · Inside the Stronghold | 59,9 | 59,9 | 0,0 % | 13,0 | 16,8 | 20,7 | 17,6 | 0 |
| 405 · Rapid Fire Assault | 59,9 | 59,9 | 0,0 % | 11,6 | 16,9 | 19,5 | 17,4 | 0 |
| 407 · A Desperate Race | 49,1 | 59,9 | 22,1 % | 14,8 | 17,5 | 22,0 | 17,7 | 0 |
| 504 · Bentley Comes Through | 50,6 | 59,9 | 18,4 % | 8,0 | 17,2 | 134,2 | 17,9 | 0 |
| 506 · Sinking Peril | 40,9 | 59,9 | 46,5 % | 15,4 | 16,9 | 33,4 | 17,6 | 9 |
| 508 · A Strange Reunion | 55,7 | 59,9 | 7,6 % | 12,8 | 17,2 | 21,4 | 18,0 | 0 |

## Cómo interpretar las mediciones

El reloj de la Wii emulada acumula todos los intervalos entre dos lecturas del mando. El intervalo incluye la presentación y espera de vídeo. El trabajo se mide hasta justo antes de presentar la imagen y puede incluir esperas de audio. El percentil 95 y el pico se calculan sobre el intervalo completo. La última columna cuenta los cuadros que superan el presupuesto de trabajo. Una media de 59,94 FPS alcanza el límite de refresco de esta salida y por sí sola no demuestra estabilidad. Ninguno de estos valores mide por separado la ocupación real de CPU y GPU.

Se descartaron los primeros 18 cuadros y se reservaron los últimos ocho para recuperar los contadores. Se registraron 46 entradas en orden con 64 cuadros por escena. Las tres entradas auxiliares se excluyen de los recuentos de mapas. La segunda prueba utilizó 246 cuadros por mapa. Ambas se ejecutaron con el mismo binario instrumentado, sin reloj fijo. Las tablas describen solo esos tramos, con duraciones de simulación que pueden variar con los FPS.

La comparación visual usó los perfiles `RunXR` y `XDirectAll`. Estos comandos se utilizaban desde `wii/` para leer los perfiles de la prueba local.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

```powershell
python -B test/sweep.py SweepP2 BroadwayAll
python -B test/sweep.py DuraP2 BroadwayLong
python -B test/checkxfb.py RunXR XDirectAll --frames 60
python -B test/checkmix.py MixCheck
```

Para repetir la prueba gráfica se usan las opciones `--lockstep --xfb` de `test/levels.py` y perfiles nuevos. La opción adicional `--p2-ref` requiere los objetos anteriores guardados en `engine/out/prevTime`. La prueba de rendimiento se construye por separado con `--sweep`.

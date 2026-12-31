# Sly Raccoon para Wii · 0.5 Prueba 2

> **Archivo histórico · Pruebas de 0.5.** P1 y P2 identifican dos ensayos de optimización. Se conservan el criterio original de 16 ms y su método de medición.
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

Las cuatro escenas más costosas de la Prueba 1 mejoraron entre un 10,8 % y un 27,6 % de FPS estimados en la repetición de 220 cuadros. En *The Gunboat Graveyard*, el dibujo pasó de 38,6 a 28,2 ms de media. Solo esa fase ya superaba los 16 ms.

## Cuatro mapas exigentes

Se eligieron las cuatro entradas más lentas de P1 antes de repetirlas. En cada mapa se cargaron 246 cuadros consecutivos y se midieron los 220 del índice 18 al 237. Los tiempos se expresan en milisegundos. **Trabajo** es el tiempo medio desde el mando hasta justo antes de copiar la imagen. **P95** y **Pico** corresponden al intervalo total entre cuadros. El 95 % de los intervalos está en el valor P95 o por debajo.

| ID | Mapa | FPS P1 | FPS P2 | Cambio | Trabajo P1 | Trabajo P2 | P95 P2 | Pico P2 | Cuadros P2 > 16 ms de trabajo |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 107 | The Gunboat Graveyard | 21,4 | 27,3 | +27,6 % | 46,7 | 36,6 | 41,3 | 44,6 | 220/220 |
| 201 | Muggshot's Turf | 34,0 | 38,5 | +13,0 % | 29,3 | 25,9 | 35,1 | 162,2 | 220/220 |
| 402 | Flaming Temple of Flame | 35,0 | 38,8 | +10,8 % | 28,6 | 25,8 | 33,1 | 34,9 | 220/220 |
| 502 | Burning Rubber | 27,8 | 35,2 | +26,6 % | 35,9 | 28,4 | 36,4 | 157,9 | 220/220 |

Los 880 cuadros de P2 superaron los 16 ms de trabajo antes de la copia. Los picos de *Muggshot's Turf* y *Burning Rubber* siguen siendo importantes. Para el primero, el máximo pasó de 159,6 a 162,2 ms. En el segundo pasó de 168,5 a 157,9 ms. No se determinó qué parte del motor o del acceso a datos explica esos dos picos. La columna de dibujo mide envío de geometría y efectos, con las posibles esperas y el trabajo de audio concurrente.

## Entradas de los 43 mapas y tres escenas adicionales

La prueba corta midió 38 cuadros seguidos en cada entrada, del índice 18 al 55. Son 1.748 cuadros por compilación, 1.634 de ellos en los 43 mapas con ID hexadecimal a partir del 100. P1 y P2 son las pruebas 1 y 2 de la versión 0.5.

- En los 43 mapas bajó el tiempo medio de trabajo previo a la copia. La mediana de ese coste entre mapas pasó de 20,13 a 17,56 ms. La mediana de las reducciones porcentuales por mapa fue del 12,6 %. La mediana de mejora en FPS fue del 9,1 %.
- 16 entradas promediaron al menos 59 FPS, frente a 12 en P1. En 17 entradas el trabajo medio fue de 16 ms o menos y solo 9 mantuvieron ese presupuesto en todos los cuadros de la muestra, frente a 5 en P1. En P2 hubo 991 cuadros de trabajo por encima de 16 ms, frente a 1.126 en P1.
- En *Two to Tango* y *Bentley Comes Through* el promedio bajó unos 0,18 FPS. En cuatro mapas al límite de refresco hubo variaciones negativas inferiores a 0,001 FPS. Un pico de 134,2 ms en el mapa 504 muestra por qué una media basada solo en capturas puede ocultar problemas.

| ID | Mapa | FPS P1 | FPS P2 | Cambio | Trabajo P1 | Trabajo P2 | P95 P2 | Pico P2 | Cuadros P2 > 16 ms de trabajo |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 002 | Splash | 59,9 | 59,9 | 0,0 % | 0,8 | 0,8 | 16,7 | 17,4 | 0/38 |
| 003 | Paris, France | 59,2 | 59,9 | +1,2 % | 16,8 | 14,6 | 19,9 | 22,3 | 15/38 |
| 004 | The Hideout | 59,9 | 59,9 | 0,0 % | 6,3 | 5,6 | 19,4 | 19,6 | 0/38 |
| 100 | A Stealthy Approach | 59,9 | 59,9 | 0,0 % | 9,5 | 9,0 | 19,1 | 19,9 | 0/38 |
| 101 | Prowling the Grounds | 54,9 | 59,9 | +9,1 % | 18,2 | 16,4 | 17,7 | 17,8 | 29/38 |
| 102 | High Class Heist | 59,6 | 59,9 | +0,6 % | 13,2 | 11,8 | 19,0 | 19,3 | 0/38 |
| 103 | Into the Machine | 54,7 | 59,9 | +9,5 % | 18,3 | 15,6 | 19,1 | 19,8 | 21/38 |
| 104 | A Cunning Disguise | 57,8 | 59,9 | +3,7 % | 16,5 | 13,0 | 21,4 | 23,6 | 15/38 |
| 105 | The Fire Down Below | 59,8 | 59,9 | +0,2 % | 14,9 | 12,7 | 17,7 | 19,3 | 0/38 |
| 106 | Treasure in the Depths | 59,9 | 59,9 | 0,0 % | 5,4 | 5,2 | 19,3 | 19,6 | 0/38 |
| 107 | The Gunboat Graveyard | 21,9 | 28,8 | +31,5 % | 45,7 | 34,7 | 38,6 | 39,6 | 38/38 |
| 108 | The Eye of the Storm | 38,7 | 45,3 | +17,0 % | 25,7 | 22,0 | 26,2 | 27,4 | 38/38 |
| 200 | A Rocky Start | 59,9 | 59,9 | 0,0 % | 5,6 | 5,0 | 19,2 | 20,0 | 0/38 |
| 201 | Muggshot's Turf | 26,4 | 31,9 | +21,1 % | 37,9 | 31,3 | 36,5 | 165,8 | 38/38 |
| 202 | Boneyard Casino | 59,9 | 59,9 | 0,0 % | 14,3 | 12,9 | 19,3 | 19,4 | 0/38 |
| 203 | Murray's Big Gamble | 49,6 | 55,9 | +12,7 % | 20,1 | 17,9 | 19,0 | 19,3 | 36/38 |
| 204 | At the Dog Track | 41,2 | 50,1 | +21,8 % | 24,3 | 19,9 | 21,3 | 21,3 | 38/38 |
| 205 | Two to Tango | 59,9 | 59,8 | -0,3 % | 14,6 | 13,3 | 18,9 | 19,5 | 1/38 |
| 206 | Straight to the Top | 40,1 | 46,0 | +14,6 % | 24,9 | 21,7 | 23,3 | 26,2 | 38/38 |
| 207 | Back Alley Heist | 37,2 | 42,5 | +14,2 % | 26,9 | 23,4 | 26,5 | 26,6 | 38/38 |
| 208 | Last Call | 59,9 | 59,9 | 0,0 % | 15,6 | 14,5 | 19,1 | 21,1 | 14/38 |
| 300 | The Dread Swamp Path | 59,9 | 59,9 | 0,0 % | 14,8 | 12,5 | 18,1 | 19,2 | 1/38 |
| 301 | The Swamp's Dark Center | 48,2 | 51,1 | +5,9 % | 20,7 | 19,5 | 20,5 | 20,6 | 36/38 |
| 302 | The Lair of the Beast | 44,6 | 51,3 | +15,1 % | 22,4 | 19,5 | 20,5 | 20,5 | 38/38 |
| 303 | A Grave Undertaking | 52,4 | 56,4 | +7,6 % | 19,0 | 17,5 | 20,1 | 20,4 | 31/38 |
| 304 | Piranha Lake | 49,4 | 57,4 | +16,2 % | 20,2 | 17,1 | 19,4 | 20,0 | 29/38 |
| 305 | Descent into Danger | 58,5 | 58,6 | +0,2 % | 15,2 | 13,2 | 20,0 | 32,3 | 1/38 |
| 306 | A Ghastly Voyage | 42,5 | 46,6 | +9,8 % | 23,5 | 21,2 | 18,5 | 176,6 | 28/38 |
| 307 | Down Home Cooking | 59,9 | 59,9 | 0,0 % | 10,7 | 9,2 | 21,0 | 21,0 | 0/38 |
| 308 | A Deadly Dance | 46,2 | 55,7 | +20,5 % | 21,6 | 17,9 | 19,3 | 22,4 | 32/38 |
| 400 | A Perilous Ascent | 59,9 | 59,9 | 0,0 % | 9,7 | 9,1 | 21,4 | 21,9 | 0/38 |
| 401 | Inside the Stronghold | 57,8 | 59,9 | +3,6 % | 17,2 | 15,1 | 19,5 | 20,7 | 23/38 |
| 402 | Flaming Temple of Flame | 30,8 | 35,7 | +15,9 % | 32,5 | 28,0 | 33,0 | 33,7 | 38/38 |
| 403 | The Unseen Foe | 52,7 | 53,9 | +2,3 % | 18,9 | 18,5 | 19,9 | 20,0 | 33/38 |
| 404 | The King of the Hill | 41,2 | 46,2 | +12,3 % | 24,2 | 21,6 | 23,3 | 23,3 | 38/38 |
| 405 | Rapid Fire Assault | 59,9 | 59,9 | 0,0 % | 14,0 | 12,0 | 18,8 | 19,5 | 0/38 |
| 406 | Duel by the Dragon | 44,9 | 50,0 | +11,3 % | 22,3 | 20,0 | 21,9 | 22,1 | 35/38 |
| 407 | A Desperate Race | 40,9 | 49,1 | +20,0 % | 24,4 | 20,3 | 21,8 | 22,0 | 36/38 |
| 408 | Flame Fu! | 54,4 | 58,2 | +7,0 % | 17,9 | 17,0 | 20,0 | 23,5 | 29/38 |
| 500 | A Hazardous Path | 48,7 | 56,2 | +15,4 % | 20,3 | 17,8 | 19,6 | 19,9 | 33/38 |
| 502 | Burning Rubber | 36,4 | 42,9 | +18,0 % | 27,5 | 23,3 | 25,6 | 27,2 | 38/38 |
| 503 | A Daring Rescue | 42,4 | 46,6 | +10,0 % | 23,5 | 21,3 | 22,0 | 25,5 | 38/38 |
| 504 | Bentley Comes Through | 50,8 | 50,6 | -0,4 % | 14,0 | 13,5 | 22,3 | 134,2 | 4/38 |
| 505 | A Temporary Truce | 38,2 | 44,6 | +16,7 % | 26,1 | 22,4 | 27,8 | 30,1 | 37/38 |
| 506 | Sinking Peril | 38,8 | 40,9 | +5,5 % | 25,8 | 24,4 | 33,1 | 33,4 | 38/38 |
| 508 | A Strange Reunion | 48,8 | 55,7 | +14,1 % | 20,2 | 17,6 | 20,1 | 21,4 | 31/38 |

## Qué se optimizó y qué se comprobó

El código nuevo usa operaciones de dos componentes del procesador PowerPC de Wii para transformar pares de vértices y calcular sus normales, iluminación y niebla. Las luces con proyección que requieren el cálculo por vértice conservan la ruta anterior. Para los cambios de posición se puede reutilizar el espacio reservado para la geometría y se invalida la entrada de caché antes de modificarla. Las animaciones recorren los pesos activos en el orden original. No se redujeron polígonos, texturas, sombras, resolución ni distancia de dibujo respecto de P1. El ejecutable normal conserva los controles y la lógica de P1. No se aplicó overclock ni se programó un salto de cuadros.

Se ejecutó una compilación de diagnóstico en 107, 201, 402, 502, 306, 508, 101 y 404. En el mismo estado de simulación se calcularon por ambas rutas las posiciones, coordenadas de textura y normales de 1.506.880 vértices rígidos. Se compararon también sus límites, los colores de 3.268.834 vértices iluminados y 7.364.350 actualizaciones de niebla. No se observaron diferencias en esos valores. El perfil de este control se denominó `PairsP2C`.

Esta verificación cubre la aritmética probada respecto a P1. La comparación de capturas entre ejecuciones también mostró diferencias, incluidas variaciones del entrelazado, por lo que no se certifica identidad de imagen. En la escena 403 se ve una silueta oscura en la parte superior en ambas pruebas. Falta comparar con PS2 los materiales, transparencias, sombras, retratos, animaciones y audio. Se probaron entradas de todos los mapas. No se completó una partida manual en P2 ni se midió una Wii física.

## Cómo interpretar los números

El diagnóstico de Dolphin usa el reloj emulado de Wii. Se suman los intervalos consecutivos del bucle completo, con espera de vídeo, y se dividen los cuadros medidos entre ese tiempo. Se limita la cifra a los 59,94 Hz de la salida NTSC. El intervalo de referencia es 16,68 ms. El presupuesto de 16 ms deja unos 0,68 ms antes del siguiente refresco. La prueba de entrada excluye la carga inicial. Un mismo índice puede representar un momento distinto de la animación con otra velocidad de simulación. Las entradas y repeticiones no cubren todos los combates ni la situación más lenta posible.

La prueba recoge todos los intervalos en memoria y repite el resumen al final de cada escena. El tiempo de prueba incluye el coste de la instrumentación. Las capturas de Dolphin pueden omitir cuadros intermedios sin perder los intervalos acumulados. Las cifras de P1 se volvieron a medir con el mismo contador y con los objetos de dibujo de la primera prueba. El código normal de juego no incluye las herramientas de prueba.

### Referencia histórica de la versión 0.4

Para comparar con la 0.4 se usó el método anterior, que solo conserva índices recuperados en ambas capturas. En 1.421 pares de los 43 mapas, entre 22 y 38 por mapa, la mejora mediana estimada respecto a la 0.4 fue del 99,6 %. En 39 entradas la estimación superó el 60 %. Las otras cuatro ya estaban al límite de refresco en la 0.4. Esta comparación puede omitir picos y tiene menos precisión que el nuevo contador. Por ejemplo, para 504 el método anterior estima 58,8 FPS en P2 y el registro completo da 50,6. No se ha demostrado una mejora sostenida del 60 % en cada mapa.

El ejecutable de juego llegó a la pantalla de inicio en París con imagen y audio en Dolphin. En una ejecución aparte, el medidor escribió cuatro bloques en la SD virtual. El primero de París incluyó un pico de 836,1 ms al arrancar, fuera de la ventana de las pruebas de entrada. El siguiente bloque de 300 cuadros de París promedió 59,90 FPS con un máximo de trabajo de 27,2 ms. Esta variación también impide concluir que haya margen estable.

### Medidor de P2

El [medidor interno](../../wii/test/meter05.py) registraba en `FPS05P2.CSV` la espera de GX y la espera de vídeo por separado, el máximo de trabajo y el número de cuadros por encima de 16 ms. La sincronización adicional y la escritura del archivo tienen un coste. Para determinar la ocupación independiente de CPU y GPU se requieren otras mediciones.

### Procedimiento registrado en P2

Se compararon los perfiles de entrada `SweepP1` y `SweepP2` y las series largas `DuraP1` y `DuraP2`. Los comandos de lectura partían de la raíz de la compilación privada y requerían los registros correspondientes en `wii/engine/out`.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

```powershell
python -B wii/test/sweep.py SweepP1 SweepP2
python -B wii/test/sweep.py DuraP1 DuraP2
```

Para nuevas mediciones usa `levels.py --sweep` tras compilar el motor y perfiles nuevos con `check_levels.py`. Usa 64 cuadros para las 46 escenas en orden o 246 cuadros para 0x107, 0x201, 0x402 y 0x502. El lector `sweep.py PERFIL CUADROS` exporta los datos acumulados. La opción de desarrollo `--baseline-p1` requiere una copia de los objetos `render.o` y `raster.o` de las fuentes de P1 en `wii/engine/out/baselineP1`. Se usaron perfiles independientes y una tarjeta virtual de prueba. El reloj fijo de comparación visual se excluyó de las mediciones de rendimiento.

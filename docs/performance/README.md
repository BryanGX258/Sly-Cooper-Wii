# Rendimiento de Sly 1 en Wii

**La versión 0.6 sigue pendiente.** Solo se publicará al demostrar 60 FPS estables en todos los mapas. El objetivo de capacidad es 75 FPS antes de sincronizar la salida.

En las pruebas de Dolphin, **39 de 43 mapas** respetaron el presupuesto de trabajo de 16,67 ms en todas las muestras. Hubo 394 excesos entre 4.494 cuadros. Los mapas con excesos fueron The Gunboat Graveyard, Muggshot's Turf, Burning Rubber, Sinking Peril.

**38 de 43 mapas** promediaron al menos 75 FPS sin esperar al vídeo. En 33 de ellos todos los intervalos duraron como máximo 13,33 ms. Aún quedan por debajo de la media solicitada The Gunboat Graveyard, The Eye of the Storm, Back Alley Heist, Flaming Temple of Flame, Burning Rubber.

Las pruebas cubren fragmentos de la edición PAL SCES-50917 con salida Wii NTSC 480i a 640 × 480. No certifican el rendimiento de una Wii física, una partida completa ni la equivalencia gráfica con PS2.

[Versión por mapa](versiones.csv) · [Todos los barridos](entradas.csv) · [Resultados actuales](actual.csv) · [Detalle de recorridos](tramos.csv) · [Registros completos de Foam](raw/) · [Informe del muelle](muelle.md) · [Informes previos](../reports/)

[Ensayos posteriores de mallas pequeñas y control de imagen](gx.md). Son pruebas parciales de diagnóstico. Las tablas de este informe usan la última batería completa del motor activo.

## Resultados actuales por mapa

Cada fila combina una entrada de 38 intervalos y, en doce mapas, una segunda prueba de 220. The Gunboat Graveyard añade otros 220 en movimiento con dos secuencias de doble salto. El promedio se calcula dividiendo el total de cuadros entre la suma de sus duraciones.

- **Vídeo** indica los FPS del motor con la salida sincronizada, limitada a unos 59,94 campos por segundo. **Excesos** cuenta cuadros por encima de 16,67 ms de trabajo antes de presentar.
- **Capacidad** indica los FPS al omitir la espera vertical. Cada cuadro conserva la actualización del juego, el dibujo, la copia de imagen y la espera de GX. **Más de 13,33 ms** y **Pico** pertenecen a esta segunda prueba.

| ID | Mapa | Muestras | Vídeo FPS | Excesos | Capacidad FPS | Más de 13,33 ms | Pico ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0x100 | A Stealthy Approach | 38 | 59,94 | 0 | 159,01 | 0 | 6,83 |
| 0x101 | Prowling the Grounds | 38 | 59,94 | 0 | 104,41 | 0 | 10,63 |
| 0x102 | High Class Heist | 38 | 59,94 | 0 | 135,49 | 0 | 8,55 |
| 0x103 | Into the Machine | 38 | 59,94 | 0 | 107,29 | 0 | 11,82 |
| 0x104 | A Cunning Disguise | 38 | 59,94 | 0 | 137,64 | 0 | 8,52 |
| 0x105 | The Fire Down Below | 38 | 59,94 | 0 | 116,32 | 0 | 9,33 |
| 0x106 | Treasure in the Depths | 38 | 59,94 | 0 | 249,52 | 0 | 4,58 |
| 0x107 | The Gunboat Graveyard | 478 | 58,10 | 349 | 58,37 | 478 | 19,35 |
| 0x108 | The Eye of the Storm | 258 | 59,94 | 0 | 74,21 | 161 | 14,91 |
| 0x200 | A Rocky Start | 38 | 59,94 | 0 | 284,49 | 0 | 4,88 |
| 0x201 | Muggshot's Turf | 258 | 59,94 | 1 | 76,07 | 140 | 19,71 |
| 0x202 | Boneyard Casino | 38 | 59,94 | 0 | 116,56 | 0 | 9,95 |
| 0x203 | Murray's Big Gamble | 38 | 59,94 | 0 | 83,28 | 0 | 12,71 |
| 0x204 | At the Dog Track | 38 | 59,94 | 0 | 86,32 | 0 | 12,11 |
| 0x205 | Two to Tango | 38 | 59,94 | 0 | 114,46 | 0 | 9,50 |
| 0x206 | Straight to the Top | 258 | 59,94 | 0 | 80,79 | 0 | 13,31 |
| 0x207 | Back Alley Heist | 258 | 59,94 | 0 | 69,42 | 258 | 15,03 |
| 0x208 | Last Call | 38 | 59,94 | 0 | 120,80 | 0 | 9,37 |
| 0x300 | The Dread Swamp Path | 38 | 59,94 | 0 | 127,48 | 0 | 9,25 |
| 0x301 | The Swamp's Dark Center | 38 | 59,92 | 0 | 97,56 | 0 | 10,87 |
| 0x302 | The Lair of the Beast | 38 | 59,94 | 0 | 85,68 | 0 | 12,36 |
| 0x303 | A Grave Undertaking | 38 | 59,94 | 0 | 113,59 | 0 | 9,66 |
| 0x304 | Piranha Lake | 38 | 59,94 | 0 | 94,13 | 0 | 11,44 |
| 0x305 | Descent into Danger | 258 | 59,94 | 0 | 112,64 | 0 | 10,58 |
| 0x306 | A Ghastly Voyage | 258 | 59,94 | 0 | 101,97 | 2 | 16,34 |
| 0x307 | Down Home Cooking | 38 | 59,94 | 0 | 177,15 | 0 | 6,77 |
| 0x308 | A Deadly Dance | 38 | 59,94 | 0 | 97,22 | 0 | 10,96 |
| 0x400 | A Perilous Ascent | 38 | 59,94 | 0 | 179,67 | 0 | 6,61 |
| 0x401 | Inside the Stronghold | 38 | 59,94 | 0 | 114,06 | 0 | 10,21 |
| 0x402 | Flaming Temple of Flame | 258 | 59,94 | 0 | 71,41 | 220 | 14,97 |
| 0x403 | The Unseen Foe | 258 | 59,94 | 0 | 102,37 | 0 | 10,61 |
| 0x404 | The King of the Hill | 258 | 59,94 | 0 | 97,95 | 46 | 14,53 |
| 0x405 | Rapid Fire Assault | 38 | 59,94 | 0 | 126,35 | 0 | 8,93 |
| 0x406 | Duel by the Dragon | 38 | 59,94 | 0 | 87,14 | 0 | 12,65 |
| 0x407 | A Desperate Race | 38 | 59,94 | 0 | 101,97 | 0 | 10,65 |
| 0x408 | Flame Fu! | 38 | 59,94 | 0 | 120,64 | 0 | 9,94 |
| 0x500 | A Hazardous Path | 38 | 59,94 | 0 | 93,20 | 0 | 11,34 |
| 0x502 | Burning Rubber | 258 | 59,45 | 43 | 69,34 | 197 | 19,92 |
| 0x503 | A Daring Rescue | 38 | 59,94 | 0 | 83,03 | 0 | 12,55 |
| 0x504 | Bentley Comes Through | 38 | 59,94 | 0 | 192,02 | 0 | 8,64 |
| 0x505 | A Temporary Truce | 38 | 59,94 | 0 | 91,99 | 1 | 13,70 |
| 0x506 | Sinking Peril | 258 | 59,94 | 1 | 81,83 | 83 | 16,56 |
| 0x508 | A Strange Reunion | 38 | 59,94 | 0 | 114,53 | 0 | 10,12 |

## FPS de entrada por versión

Esta tabla compara solo el comienzo de cada mapa. El guion indica que no hay una medición comparable. La 0.1 probaba componentes sin iniciar la campaña. P1 y P2 son las pruebas internas de la 0.5. Foam identifica la última compilación de trabajo. El número 0.6 queda reservado para el lanzamiento.

| ID | Mapa | 0.1 | 0.2* | 0.3* | 0.4* | 0.5 P1 | 0.5 P2 | Foam | 0.6 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0x100 | A Stealthy Approach | — | 31,83 | 34,31 | 59,94 | 59,94 | 59,94 | 59,94 | — |
| 0x101 | Prowling the Grounds | — | 20,37 | 24,01 | 30,08 | 54,93 | 59,94 | 59,94 | — |
| 0x102 | High Class Heist | — | — | 30,02 | 31,25 | 59,58 | 59,94 | 59,94 | — |
| 0x103 | Into the Machine | — | — | 26,27 | 30,02 | 54,72 | 59,94 | 59,94 | — |
| 0x104 | A Cunning Disguise | — | — | 29,22 | 27,88 | 57,80 | 59,94 | 59,94 | — |
| 0x105 | The Fire Down Below | — | — | 30,03 | 28,16 | 59,80 | 59,94 | 59,94 | — |
| 0x106 | Treasure in the Depths | — | — | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | — |
| 0x107 | The Gunboat Graveyard | — | 10,87 | 12,17 | 12,67 | 21,87 | 28,76 | 59,72 | — |
| 0x108 | The Eye of the Storm | — | — | 19,53 | 18,73 | 38,72 | 45,32 | 59,94 | — |
| 0x200 | A Rocky Start | — | — | 55,27 | 59,94 | 59,94 | 59,94 | 59,94 | — |
| 0x201 | Muggshot's Turf | — | 3,70 | 14,99 | 16,24 | 26,37 | 31,94 | 59,94 | — |
| 0x202 | Boneyard Casino | — | — | 30,03 | 30,03 | 59,94 | 59,94 | 59,94 | — |
| 0x203 | Murray's Big Gamble | — | — | 20,00 | 29,60 | 49,61 | 55,89 | 59,94 | — |
| 0x204 | At the Dog Track | — | — | 20,00 | 19,98 | 41,17 | 50,14 | 59,94 | — |
| 0x205 | Two to Tango | — | — | 30,02 | 30,03 | 59,94 | 59,76 | 59,94 | — |
| 0x206 | Straight to the Top | — | — | 20,00 | 20,06 | 40,08 | 45,95 | 59,94 | — |
| 0x207 | Back Alley Heist | — | — | 20,00 | 20,04 | 37,19 | 42,46 | 59,94 | — |
| 0x208 | Last Call | — | — | 30,02 | 30,00 | 59,94 | 59,94 | 59,94 | — |
| 0x300 | The Dread Swamp Path | — | — | 28,99 | 30,03 | 59,94 | 59,94 | 59,94 | — |
| 0x301 | The Swamp's Dark Center | — | — | 20,10 | 26,24 | 48,24 | 51,11 | 59,92 | — |
| 0x302 | The Lair of the Beast | — | — | 20,00 | 25,63 | 44,55 | 51,26 | 59,94 | — |
| 0x303 | A Grave Undertaking | — | — | 23,40 | 28,40 | 52,45 | 56,42 | 59,94 | — |
| 0x304 | Piranha Lake | — | — | 23,42 | 28,81 | 49,36 | 57,35 | 59,94 | — |
| 0x305 | Descent into Danger | — | — | 30,17 | 28,92 | 58,55 | 58,64 | 59,94 | — |
| 0x306 | A Ghastly Voyage | — | — | 16,47 | 26,23 | 42,47 | 46,62 | 59,94 | — |
| 0x307 | Down Home Cooking | — | — | 33,84 | 35,98 | 59,93 | 59,94 | 59,94 | — |
| 0x308 | A Deadly Dance | — | — | 19,98 | 23,48 | 46,24 | 55,71 | 59,94 | — |
| 0x400 | A Perilous Ascent | — | — | 33,35 | 59,94 | 59,94 | 59,94 | 59,94 | — |
| 0x401 | Inside the Stronghold | — | — | 23,41 | 30,04 | 57,84 | 59,94 | 59,94 | — |
| 0x402 | Flaming Temple of Flame | — | 9,20 | 15,27 | 17,45 | 30,79 | 35,68 | 59,94 | — |
| 0x403 | The Unseen Foe | — | — | 21,00 | 28,24 | 52,73 | 53,92 | 59,94 | — |
| 0x404 | The King of the Hill | — | — | 20,00 | 20,24 | 41,19 | 46,25 | 59,94 | — |
| 0x405 | Rapid Fire Assault | — | — | 30,03 | 31,27 | 59,94 | 59,94 | 59,94 | — |
| 0x406 | Duel by the Dragon | — | — | 20,00 | 25,84 | 44,87 | 49,96 | 59,94 | — |
| 0x407 | A Desperate Race | — | — | 20,14 | 22,04 | 40,89 | 49,07 | 59,94 | — |
| 0x408 | Flame Fu! | — | — | 22,71 | 29,19 | 54,44 | 58,25 | 59,94 | — |
| 0x500 | A Hazardous Path | — | — | 20,00 | 23,49 | 48,69 | 56,19 | 59,94 | — |
| 0x502 | Burning Rubber | — | — | 17,87 | 20,88 | 36,37 | 42,91 | 59,94 | — |
| 0x503 | A Daring Rescue | — | — | 20,00 | 21,53 | 42,37 | 46,62 | 59,94 | — |
| 0x504 | Bentley Comes Through | — | — | 26,04 | 34,76 | 50,80 | 50,62 | 59,94 | — |
| 0x505 | A Temporary Truce | — | — | 20,04 | 22,34 | 38,23 | 44,63 | 59,94 | — |
| 0x506 | Sinking Peril | — | — | 20,00 | 22,27 | 38,79 | 40,91 | 59,94 | — |
| 0x508 | A Strange Reunion | — | — | 21,00 | 26,06 | 48,84 | 55,72 | 59,94 | — |

### Cómo leer el historial

- **Estimaciones antiguas (columnas con asterisco).** Las capturas pueden repetir u omitir cuadros. Se usa una sola lectura por índice, se calcula 1.000 dividido por la duración media en milisegundos y se aplica el límite de 59,94. El reloj de estas capturas tiene una resolución de 0,1 ms. El tamaño de cada muestra está en [versiones.csv](versiones.csv).
- **0.2.** El perfil Perf02A de la recompilación de diagnóstico ofrece intervalos para cinco mapas, entre los cuadros 18 y 52. Los demás quedan sin estimación.
- **0.3.** Se recuperaron los intervalos legibles de los cuadros 18 a 31 del recorrido de carga Verify03SD. La ventana es corta. Las [lecturas de 0.2 y 0.3](capturas-antiguas.csv) incluyen el tiempo de trabajo por separado.
- **0.4.** Se usó la columna fps_base del perfil MapBase04 en la comparación con SweepP2. Se emparejaron 1.421 índices de los cuadros 18 a 55 en los 43 mapas.
- **Desde 0.5 P1.** El motor de diagnóstico acumula los 38 intervalos seguidos en cada entrada. P1 y P2 se midieron con el mismo contador. Las pruebas descartan los 18 cuadros de calentamiento y los ocho destinados a recuperar el resumen.

## Avance entre pruebas internas

Cada columna muestra los FPS con vídeo de una revisión intermedia. El CSV de [entradas](entradas.csv) también conserva PagesAll, GunsSweep y BerthSweep, los milisegundos medios de trabajo, el percentil 95 y los picos. Se excluyen la presentación, París y el escondite. Las diferencias de duración pueden cambiar el punto alcanzado por la simulación.

| ID | Mapa | Broadway | Cut | Cove | Lamp | Wave | Reef | Surf | Foam |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0x100 | A Stealthy Approach | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x101 | Prowling the Grounds | 59,94 | 59,94 | 59,88 | 59,89 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x102 | High Class Heist | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x103 | Into the Machine | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x104 | A Cunning Disguise | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x105 | The Fire Down Below | 59,94 | 59,93 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x106 | Treasure in the Depths | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x107 | The Gunboat Graveyard | 37,88 | 39,96 | 44,51 | 49,43 | 53,13 | 59,06 | 59,55 | 59,72 |
| 0x108 | The Eye of the Storm | 54,33 | 56,97 | 59,07 | 59,88 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x200 | A Rocky Start | 59,94 | 59,94 | 59,88 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x201 | Muggshot's Turf | 47,75 | 51,63 | 57,46 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x202 | Boneyard Casino | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x203 | Murray's Big Gamble | 58,63 | 59,94 | 59,94 | 59,94 | 59,92 | 59,94 | 59,94 | 59,94 |
| 0x204 | At the Dog Track | 54,48 | 56,80 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x205 | Two to Tango | 59,94 | 59,93 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x206 | Straight to the Top | 52,21 | 54,43 | 59,16 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x207 | Back Alley Heist | 46,51 | 48,96 | 54,12 | 59,50 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x208 | Last Call | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x300 | The Dread Swamp Path | 59,91 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x301 | The Swamp's Dark Center | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,92 |
| 0x302 | The Lair of the Beast | 59,30 | 59,53 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x303 | A Grave Undertaking | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x304 | Piranha Lake | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x305 | Descent into Danger | 59,94 | 59,94 | 59,94 | 59,94 | 59,88 | 59,94 | 59,94 | 59,94 |
| 0x306 | A Ghastly Voyage | 59,89 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,91 | 59,94 |
| 0x307 | Down Home Cooking | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x308 | A Deadly Dance | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x400 | A Perilous Ascent | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x401 | Inside the Stronghold | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x402 | Flaming Temple of Flame | 46,84 | 50,13 | 57,71 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x403 | The Unseen Foe | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x404 | The King of the Hill | 49,00 | 51,26 | 55,47 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x405 | Rapid Fire Assault | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x406 | Duel by the Dragon | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x407 | A Desperate Race | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x408 | Flame Fu! | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x500 | A Hazardous Path | 59,82 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x502 | Burning Rubber | 48,06 | 50,87 | 59,63 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x503 | A Daring Rescue | 54,79 | 56,34 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x504 | Bentley Comes Through | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |
| 0x505 | A Temporary Truce | 54,46 | 57,15 | 59,94 | 59,94 | 59,94 | 59,92 | 59,94 | 59,94 |
| 0x506 | Sinking Peril | 59,94 | 59,94 | 59,90 | 59,94 | 59,94 | 59,94 | 59,88 | 59,94 |
| 0x508 | A Strange Reunion | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 | 59,94 |

El perfil Broadway recoge el primer barrido de esta serie tras P2. Cut trabaja la geometría móvil. Cove incorpora listas GX. Lamp revisa la iluminación. Wave ajusta animación y sonido. Reef añade las pruebas de capacidad. Surf adelanta la lectura de voces y reutiliza superficies sin iluminación. Foam evita que una segunda instancia fuerce una espera de GPU para reescribir el mismo búfer.

## Procedencia

Resultados del equipo del port con [Dolphin](https://github.com/dolphin-emu/dolphin), el reloj PowerPC emulado y las herramientas de diagnóstico del proyecto. La base del motor procede de [Sly1-safehouse](https://github.com/FridiNaTor1/Sly1-safehouse), con [SafeHouse](https://github.com/FridiNaTor1/SafeHouse) como referencia. El módulo de mandos procede de [PS2-to-Wii-Recomp](https://github.com/Haisom/PS2-to-Wii-Recomp). Las tablas contienen solo nombres de mapas, identificadores y mediciones. Las celdas vacías indican datos ausentes.

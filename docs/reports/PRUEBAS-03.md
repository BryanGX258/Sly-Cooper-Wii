# Sly Raccoon para Wii · Pruebas de la versión 0.3

> **Archivo histórico · Pruebas de 0.3.** Perf02A y Perf03SD comparan seis escenas. Verify03SD registra cargas rápidas de 46 entradas, incluidas tres pantallas auxiliares.
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

Se usó una SD virtual de pruebas en Dolphin con datos propios de la edición PAL SCES-50917 en castellano. Hasta ese momento la única prueba en consola correspondía a la revisión 0.2.

Se cotejaron por SHA-256 los 1.521 archivos de datos empleados con las revisiones 0.2 y 0.3. Todos coincidieron.

## Arranque del ejecutable de la SD

Se arrancó `game.dol` en el perfil ReleaseWii03 de Dolphin con un mando emulado. Se comprobaron el menú en castellano y el inicio de partida en París. En la conversación con los prismáticos se vieron ambos retratos, el movimiento de la cámara y el texto del diálogo. El perfil de Dolphin generó las pulsaciones del mando.

## Comprobación de los dos fallos comunicados

- **Camioneta.** En A Stealthy Approach, el motor descartaba una acción del guion al aplicar a una estructura de PowerPC una comprobación de alineación de PC. Ahora conserva la acción que lanza a Sly hacia el punto de aterrizaje. En pruebas de desarrollo se vio el salto y el aterrizaje, y se registró movimiento al aplicar la palanca tras la secuencia. La corrección mantiene el guion y la trayectoria del nivel. Queda por comprobar la transición completa desde París y el escondite con una partida real.
- **Transmisor.** Se corrigió el intervalo de profundidad que ocultaba a los personajes. Se vio a Bentley en el tutorial de París y a Murray y Sly en A Desperate Race. Queda por cotejar el brillo y el efecto de barrido con PS2 en una televisión por AV.
- **Sombras.** Se comprobó la sombra de Sly en la salida de la camioneta después de conservar la lista de proyecciones hasta el final de la preparación de sombras. Los ocho mapas dinámicos disponibles tienen 128 × 128 píxeles. No se redujo la geometría de los modelos.
- **Cambios de escenario.** Un ensayo previo a la corrección de memoria se interrumpió después de 21 entradas. Se corrigió la retención de guiones y bancos de efectos. En Last Call, al final del segundo mundo, la mediana de memoria MEM2 registrada por el asignador pasó de 45,75 a 28,00 MiB. La lectura tiene una resolución de 0,25 MiB y excluye MEM1 y la sobrecarga de las reservas. La ruta de 46 entradas alcanzó el escenario final.

## Comparación con la versión 0.2

Mediana del tiempo del motor en milisegundos por fotograma, con las sombras de la 0.3 activadas. Un valor menor indica menos tiempo de proceso. Para poder medir los tiempos se recompilaron las fuentes de la 0.2 y se usó una compilación de diagnóstico de cada versión. Los perfiles Perf02A y Perf03SD usaron la misma ruta de seis escenas, con 55 fotogramas solicitados por escena. Se tomaron solo los números de fotograma del 18 al 52 legibles en ambas ejecuciones. La cantidad varía porque el emulador puede omitir o repetir imágenes.

| Escena | Muestras comunes | 0.2 (ms) | 0.3 (ms) | Descenso del tiempo |
|---|---:|---:|---:|---:|
| Paris, France | 32 | 43,85 | 27,80 | 36,6 % |
| A Stealthy Approach | 23 | 19,80 | 17,10 | 13,6 % |
| Prowling the Grounds | 35 | 39,30 | 31,80 | 19,1 % |
| The Gunboat Graveyard | 35 | 83,20 | 70,00 | 15,9 % |
| Muggshot's Turf | 35 | 263,80 | 57,00 | 78,4 % |
| Flaming Temple of Flame | 35 | 98,60 | 55,50 | 43,7 % |

El reloj del PowerPC emulado se leyó desde la consulta del mando hasta el final del dibujo de la interfaz. Se excluyen la carga inicial, la presentación de la imagen y la espera final de vídeo. El reloj de simulación y la cámara pueden avanzar a distinta velocidad entre versiones. Estas medidas describen el comienzo de cada escena. No equivalen a los FPS de una Wii, ni se pueden extrapolar al nivel completo. Varias escenas siguen por encima de los 33,3 ms que permitirían 30 imágenes por segundo.

## Recorrido de carga en una sola sesión

La prueba Verify03SD solicitó 32 fotogramas por entrada y tomó muestras de una de cada tres capturas. Se registraron las 46 entradas de la tabla del motor, incluidas la presentación, París, el escondite y los 43 escenarios de los cinco episodios. Se usaron transiciones directas con un ejecutable de diagnóstico que sustituye el bucle de arranque y añade medición al sistema de vídeo. El DOL de la SD queda separado de estas herramientas. El último fotograma de la tabla se numera desde cero.

**Alcance.** La prueba permite detectar problemas al descargar, cargar e iniciar la simulación y el dibujo. No acredita objetivos cumplidos, conversaciones completas, jefes derrotados, reapariciones, partidas guardadas o campañas terminadas. Las denominaciones de la tabla proceden de los identificadores internos del motor.

| ID | Escena | Último fotograma registrado | MEM2 (MiB) |
|---|---|---:|---:|
| `0x002` | Splash | 28 | 4,50 |
| `0x003` | Paris, France | 30 | 37,25 |
| `0x004` | The Hideout | 31 | 34,25 |
| `0x100` | A Stealthy Approach | 29 | 36,00 |
| `0x101` | Prowling the Grounds | 30 | 32,75 |
| `0x102` | High Class Heist | 31 | 31,75 |
| `0x103` | Into the Machine | 29 | 39,50 |
| `0x104` | A Cunning Disguise | 30 | 30,25 |
| `0x105` | The Fire Down Below | 31 | 29,50 |
| `0x106` | Treasure in the Depths | 28 | 14,75 |
| `0x107` | The Gunboat Graveyard | 30 | 34,50 |
| `0x108` | The Eye of the Storm | 31 | 28,00 |
| `0x200` | A Rocky Start | 28 | 39,50 |
| `0x201` | Muggshot's Turf | 30 | 39,75 |
| `0x202` | Boneyard Casino | 31 | 38,38 |
| `0x203` | Murray's Big Gamble | 29 | 34,75 |
| `0x204` | At the Dog Track | 30 | 31,25 |
| `0x205` | Two to Tango | 31 | 39,00 |
| `0x206` | Straight to the Top | 29 | 34,00 |
| `0x207` | Back Alley Heist | 30 | 34,00 |
| `0x208` | Last Call | 31 | 28,00 |
| `0x300` | The Dread Swamp Path | 29 | 39,62 |
| `0x301` | The Swamp's Dark Center | 30 | 45,75 |
| `0x302` | The Lair of the Beast | 31 | 37,25 |
| `0x303` | A Grave Undertaking | 29 | 41,75 |
| `0x304` | Piranha Lake | 30 | 25,00 |
| `0x305` | Descent into Danger | 31 | 39,00 |
| `0x306` | A Ghastly Voyage | 31 | 37,50 |
| `0x307` | Down Home Cooking | 29 | 18,25 |
| `0x308` | A Deadly Dance | 31 | 34,75 |
| `0x400` | A Perilous Ascent | 29 | 42,50 |
| `0x401` | Inside the Stronghold | 30 | 36,75 |
| `0x402` | Flaming Temple of Flame | 31 | 40,50 |
| `0x403` | The Unseen Foe | 29 | 34,75 |
| `0x404` | The King of the Hill | 30 | 34,50 |
| `0x405` | Rapid Fire Assault | 31 | 39,25 |
| `0x406` | Duel by the Dragon | 29 | 41,00 |
| `0x407` | A Desperate Race | 30 | 25,50 |
| `0x408` | Flame Fu! | 31 | 25,00 |
| `0x500` | A Hazardous Path | 29 | 28,50 |
| `0x502` | Burning Rubber | 30 | 20,00 |
| `0x503` | A Daring Rescue | 31 | 25,00 |
| `0x504` | Bentley Comes Through | 29 | 18,75 |
| `0x505` | A Temporary Truce | 30 | 27,50 |
| `0x506` | Sinking Peril | 31 | 25,75 |
| `0x508` | A Strange Reunion | 31 | 33,00 |

## Procedimiento registrado en 0.3

Estas órdenes se ejecutaban en la raíz del entorno privado de compilación de 0.3, con Python, Pillow y PowerShell 7. La variable `SLY_DOLPHIN` señalaba la carpeta de pruebas con `Dolphin-x64/Dolphin.exe` y el perfil portátil `User` configurado. La herramienta de SD creaba una imagen de 4 GiB con los datos locales del disco. Cada prueba usaba un perfil nuevo y escribía en esa misma imagen. Para repetir el ensayo utiliza una imagen de prueba aislada y cierra cada sesión antes de iniciar la siguiente.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

```powershell
python -B wii/test/sd.py
python -B wii/test/levels.py
python -B wii/test/check_levels.py Carga03 --frames 32 --limit 210
python -B wii/test/check_levels.py Tiempos03 --ids 0x100 0x101 0x107 0x201 0x402 3 --frames 55
python -B wii/test/check_levels.py Camioneta03 --ids 0x100 0x407 --frames 335 --mode image
```

El modo de imagen conserva capturas sin las marcas de medición. El modo de métricas guarda en las primeras filas de la imagen el índice de escena, el fotograma, tiempos internos y uso de memoria. Los ejecutables de prueba se generan en `wii/engine/out` y se mantienen separados de `game.dol`.

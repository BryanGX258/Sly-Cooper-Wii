# Historial de las adaptaciones de Wii

El historial reúne seis copias de fuentes conservadas y un corte posterior del trabajo en curso. Cada revisión recupera los cambios de la capa de Wii y sus pruebas. Las copias de fuentes permiten comparar los archivos de cada etapa. No se conservan todos los pasos intermedios, la fecha de cada edición ni el orden exacto en que se escribió cada función.

**0.5 P1 y P2 son pruebas de desarrollo. La versión 0.6 continúa pendiente.** Antes de publicarla hay que sostener 60 FPS en todos los mapas. La meta adicional de 75 FPS sin espera vertical mide el margen de proceso. La señal de vídeo sincronizada para Wii sigue siendo NTSC 480i.

[Resultados por versión y mapa](docs/performance/) · [Informes técnicos](docs/reports/) · [Medición del muelle](docs/performance/muelle.md) · [Índice JSON](docs/changes.json)

## Qué se recuperó

| Corte | Archivos de adaptación y pruebas | Plantillas incluidas | Hito comprobado |
| --- | ---: | ---: | --- |
| 0.1 | 34 | 11 | Diagnóstico de doce componentes en Dolphin |
| 0.2 | 58 | 15 | Primer arranque jugable de París en Wii |
| 0.3 | 63 | 16 | Salida de la camioneta y retratos en el transmisor |
| 0.4 | 71 | 16 | Agarre en la cornisa y recorrido asistido de campaña |
| 0.5 P1 | 81 | 17 | Corrección de diagonales y medición por mapa |
| 0.5 P2 | 86 | 17 | Cálculo de vértices por pares y medición separada de esperas |
| Desarrollo posterior | 112 | 21 | Listas GX, iluminación de actores y precarga de voces en el muelle |

Las cantidades incluyen los archivos de `wii/` y sus plantillas. Las herramientas nuevas de preparación del repositorio público se cuentan aparte. Los resultados históricos corresponden a pruebas con datos propios de la edición PAL SCES-50917, en castellano.

## Del diagnóstico a la campaña

### 0.1 · Diagnóstico GX

- Se adaptaron la lectura de datos, el orden de bytes, la presentación de vídeo, el mando, la mezcla de sonido y la interfaz. Las primeras mallas opacas usaban la textura difusa.
- El diagnóstico leyó las cabeceras de 46 archivos de niveles y pantallas. También comprobó geometría, fuentes, modelos, salto, vídeo MPEG-2, efectos, música y salida estéreo. Una prueba de guardado independiente se ejecutó en PC.
- Al enlazar la campaña quedaron pendientes 102 símbolos de la interfaz gráfica de PC. No hay una tasa de cuadros de la campaña para este corte.

### 0.2 · Primer arranque de París

- Se incorporaron la ruta de dibujo GX, etapas TEV, iluminación, efectos, HUD, gestión de memoria y arranque desde almacenamiento externo. La versión de desarrollo permitió iniciar París.
- La auditoría de símbolos documentó la retirada de las dependencias GLAD. Una dependencia podía ser una herramienta de diagnóstico de PC o requerir varias operaciones en Wii. El recuento de 102 mide referencias eliminadas y deja abierta la comparación visual.
- Se añadieron pruebas de montaje de la SD virtual, perfiles separados de Dolphin y comprobaciones de guardado. Los informes de consola descubrieron dos fallos reproducibles que se trataron en 0.3.

### 0.3 · Camioneta, transmisor y sombras

- En *A Stealthy Approach* se corrigió una comprobación de alineación que descartaba la acción del guion encargada de lanzar a Sly desde la camioneta. La trayectoria vuelve a depender del guion original.
- Se reparó la profundidad de los retratos del transmisor. En Dolphin se vieron Bentley en París y Murray junto a Sly en *A Desperate Race*. Las proyecciones de sombra se conservan hasta terminar su preparación.
- Se corrigió la retención de guiones y bancos de efectos durante los cambios de escena. La ruta de prueba llegó a la entrada final tras recorrer 46 entradas, incluidas pantallas auxiliares.
- Se añadieron herramientas de medición por nivel, trazas y comparación de tiempos. En *The Gunboat Graveyard* la mediana de procesamiento pasó de 83,20 a 70,00 ms entre 0.2 y 0.3 sobre 35 cuadros comunes de entrada.

### 0.4 · La cornisa de Prowling the Grounds

- Tras la primera llave, el segundo salto alcanzaba la pared, pero el contacto podía perder la arista superior. Al descender se comprueba el cruce del borde entre dos pasos de física, con el detector original en primer lugar y espacio libre para subir.
- Las pruebas volvieron a ejecutar la carrera, el doble salto y la subida con distintas pulsaciones. Se conservaron casos en los que correspondía caer, entre ellos saltos prematuros y un choque con la pared lateral.
- El recorrido asistido activó el final con entradas programadas. Queda por verificar la campaña completa con mando y confrontar progresión, física, imagen y audio con la PS2.

## Primeras pruebas de rendimiento

### 0.5 P1 · Mandos y coste de dibujo

- Se separó la calibración del Nunchuk de la cruceta para recuperar la velocidad en diagonal sin perder el control progresivo. En minijuegos de dos palancas, la cruceta permite desplazarse mientras el Nunchuk apunta.
- Se reutilizaron cálculos de geometría, iluminación y contornos y se redujeron las copias de matrices. La CPU puede preparar el cuadro siguiente durante la presentación del anterior, respetando el uso de los búferes de imagen.
- Se incorporaron el medidor de cuadros, las pruebas de diagonales y la comparación entre mapas.

### 0.5 P2 · Pares de vértices en Broadway

- La CPU de Wii procesa pares de vértices y aplica esta estrategia a luz y niebla cuando resulta compatible con el material. Se mantuvo la ruta individual para los demás casos.
- La geometría rígida en movimiento puede reutilizar memoria tras invalidar las entradas en caché. El medidor separa la espera de GX de la espera de presentación.
- En las pruebas de entrada de *The Gunboat Graveyard* sobre 220 intervalos, los FPS estimados pasaron de 21,4 a 27,3 y el dibujo bajó de 38,6 a 28,2 ms de media. Ese tramo seguía por encima del presupuesto.

## Desarrollo posterior · El muelle de The Gunboat Graveyard

Los informes de ingeniería permiten distinguir siete etapas dentro del último corte. Varias usaron diagnósticos distintos. Al comparar resultados, conviene mantener el mismo recorrido, número de intervalos y configuración de vídeo.

| Etapa | Cambio y comprobación |
| --- | --- |
| Mezclador y retratos | Lectura PCM16 por bloques, mezcla de tramos continuos y copias de profundidad limitadas a la región del retrato. Se contrastaron muestras de audio con la ruta escalar. |
| Muelle en movimiento | Se clasificaron luces por malla y se probaron envíos indexados a GX. Se añadió una ruta con carrera y dos secuencias de doble salto para observar picos fuera del punto de entrada. |
| Listas GX | Se reutilizaron registros de vértice iguales y listas de comandos de dibujo. Las pruebas separaron el efecto de cada cambio de geometría, reverberación y envío de comandos. |
| Iluminación móvil | Se prepararon datos de luz por vista y se compartieron listas locales entre piezas compatibles de un actor. Se mantuvieron las normales y los pesos de cada vértice. |
| Movimiento | Se extendió la reutilización a piezas móviles y con esqueleto compatibles. Se contrastaron atributos, pasos del mezclador e imágenes de salida. |
| Margen de CPU y GPU | Se aprovecharon normales repetidas respetando UV y costuras. Se revisó la brújula de *Muggshot’s Turf* y se separó la prueba de capacidad sin espera vertical de la ejecución sincronizada. |
| Voces del muelle | El perfil de memoria reveló una lectura de 1.859.088 bytes durante la carrera. Una precarga opcional la adelanta a la transición. El trabajo del cuadro 90 pasó aproximadamente de 38,8 a 17,7 ms en la prueba sincronizada. Sigue superando los 16,67 ms. |

Una media favorable puede ocultar cuadros lentos. Los resultados de Dolphin corresponden a tramos medidos. Quedan pendientes la validación en hardware y la comparación escena por escena con la PS2, en especial materiales, transparencias, sombras, tiempos y controles.

## Preparación del repositorio público

Se prepararon seis etiquetas de archivo, de `historia/0.1` a `historia/0.5-p2`. La rama `main` contiene el desarrollo posterior y la guía de compilación. Las fechas de Git corresponden a la importación. Para comparar dos etapas, usa por ejemplo `git diff historia/0.3 historia/0.4 -- wii`. El índice de archivos describe los cortes originales. Después se añadió `desktop_refs.json` con el inventario de 102 referencias de PC para poder repetir la auditoría de símbolos, además de documentación, capturas y comprobaciones de las mediciones.

## Ensayos de lotes pequeños y verificación de rendimiento

- [Resultados de nueve variantes](docs/performance/gx.md), con los CSV de trabajo por cuadro, las pasadas sin espera disponibles, ventanas emparejadas y comparación de vídeo en Dolphin.
- [levels.py](wii/test/levels.py) genera un objeto de diagnóstico para comparar umbrales de 12, 18, 24 o 36 índices. [dual.py](wii/test/dual.py) permite comparar imágenes a reloj fijo en el mismo ejecutable. El motor ordinario conserva 36.
- [run_benchmarks.py](tools/run_benchmarks.py) prepara las diez rutas desde una carpeta privada o verifica resultados ya existentes. Comprueba identidad de mapas, muestras y tiempos antes de calcular las medias ponderadas.

## Cómo leer el historial de fuentes

- Los cortes se prepararon mediante una lista de archivos permitidos. Quedaron fuera el disco, sus datos extraídos, los ejecutables, las partidas, las copias de proyectos externos, los archivos generados por la compilación y los empaquetadores de distribución.
- Las plantillas `*.in` señalan con `@@local_N@@` fragmentos que dependen de las fuentes de referencia. `tools/local-inputs.json` registra rutas relativas, posiciones, huellas y ajustes de espacios. `tools/materialize.py` comprueba los fragmentos de la copia privada antes de preparar las fuentes en una carpeta independiente.
- Se normalizaron los saltos de línea. Las rutas de la ISO y de Zig se indican explícitamente. El medidor de pruebas se conserva sin el empaquetador de ZIP. Los nombres de interfaces y anclajes breves permiten identificar dónde se aplica la adaptación.
- El índice compara el contenido de las adaptaciones recuperadas en cada corte con el anterior. Las rutas se indican tal como se generan en la carpeta privada. Una ruta de la lista puede aparecer con la extensión adicional `.in` en Git. Al revisar un cambio de plantilla, comprueba también `tools/local-inputs.json`.

## Índice de cambios por archivo


<details>
<summary>0.1 · 34 archivos nuevos y 0 modificados</summary>

**Nuevos**

- `wii/disc/` — `layout.py`, `prepare.py`, `verify_video.py`
- `wii/engine/` — `adapt.py`, `audio_port.py`, `check_save.py`, `console.c`, `diagnose.py`, `display.c`, `gui.c`, `gui.h`, `gui.py`, `gx.c`, `link.py`, `make.py`, `mesh.c`, `mesh.hpp`, `mesh.py`, `mesh_probe.inc`, `movie.cpp`, `native.py`, `opaque.inc`, `output.inc`, `probe.cpp`, `saving.py`, `texture_audit.py`, `textures.inc`, `threads.hpp`, `video.py`, `wii_host.c`, `window.py`
- `wii/pad/` — `generate.py`, `hardware.inc`
- `wii/storage/` — `bis.cpp`

</details>

<details>
<summary>0.2 · 24 archivos nuevos y 5 modificados</summary>

**Nuevos**

- `wii/engine/` — `alloc.cpp`, `arena.c`, `audit_gx.py`, `blip.inc`, `boot.py`, `bsp_port.py`, `draw.inc`, `fields.py`, `fx.inc`, `geometry_memory.py`, `hud.c`, `hud.hpp`, `hud.py`, `lighting.inc`, `profiler.inc`, `raster.c`, `raster.hpp`, `renderer.py`, `world.py`
- `wii/test/` — `mount.cpp`, `mount.py`, `run.ps1`, `save_test.inc`, `sd.py`

**Modificados**

- `wii/engine/` — `adapt.py`, `gx.c`, `make.py`, `native.py`, `wii_host.c`

</details>

<details>
<summary>0.3 · 5 archivos nuevos y 12 modificados</summary>

**Nuevos**

- `wii/test/` — `check_levels.py`, `cost.py`, `levels.py`, `readlevels.py`, `trace.py`

**Modificados**

- `wii/engine/` — `adapt.py`, `arena.c`, `audio_port.py`, `audit_gx.py`, `draw.inc`, `fields.py`, `fx.inc`, `gx.c`, `hud.c`, `lighting.inc`, `raster.c`, `renderer.py`

</details>

<details>
<summary>0.4 · 8 archivos nuevos y 8 modificados</summary>

**Nuevos**

- `wii/engine/` — `ledge.inc`
- `wii/test/` — `campaign.inc`, `campaign.py`, `campaign_headers.inc`, `compare.py`, `grip_check.py`, `jump_test.py`, `ledge.inc`

**Modificados**

- `wii/engine/` — `audit_gx.py`, `bsp_port.py`, `draw.inc`, `lighting.inc`, `raster.c`
- `wii/test/` — `check_levels.py`, `levels.py`, `run.ps1`

</details>

<details>
<summary>0.5 P1 · 10 archivos nuevos y 15 modificados</summary>

**Nuevos**

- `wii/engine/` — `colors05.inc`, `edgemap.inc`, `rigid05.inc`, `sim05.py`
- `wii/pad/` — `nunchuk.inc`
- `wii/test/` — `mapbench.py`, `meter05.inc`, `meter05.py`, `nunchuk.cpp`, `pad05.py`

**Modificados**

- `wii/engine/` — `audit_gx.py`, `draw.inc`, `fx.inc`, `geometry_memory.py`, `lighting.inc`, `make.py`, `renderer.py`, `wii_host.c`
- `wii/pad/` — `generate.py`, `hardware.inc`
- `wii/test/` — `check_levels.py`, `cost.py`, `jump_test.py`, `ledge.inc`, `levels.py`

</details>

<details>
<summary>0.5 P2 · 5 archivos nuevos y 10 modificados</summary>

**Nuevos**

- `wii/engine/` — `pairs05.inc`, `rigidpairs.inc`
- `wii/test/` — `checkframes.py`, `checkpairs.py`, `sweep.py`

**Modificados**

- `wii/engine/` — `audit_gx.py`, `draw.inc`, `fx.inc`, `lighting.inc`, `renderer.py`, `rigid05.inc`
- `wii/test/` — `cost.py`, `levels.py`, `meter05.inc`, `meter05.py`

</details>

<details>
<summary>Desarrollo posterior · 26 archivos nuevos y 24 modificados</summary>

**Nuevos**

- `wii/engine/` — `dialogue.inc`, `gxlist.inc`, `mixppc.inc`, `mixspan.inc`, `pcm.inc`, `roompairs.inc`, `skinpairs.inc`, `weld.inc`
- `wii/test/` — `capacity.py`, `checkadpcm.py`, `checkdialogue.py`, `checkenvelope.py`, `checkmix.py`, `checkxfb.py`, `compare_windows.py`, `dual.py`, `headroom.py`, `heapscan.py`, `light_reference.inc`, `meshcheck.py`, `mixspan.py`, `mixspan_test.cpp`, `pcm_read.cpp`, `pier_audio.py`, `pipeline.py`, `streamcheck.py`

**Modificados**

- `wii/engine/` — `audio_port.py`, `bsp_port.py`, `draw.inc`, `edgemap.inc`, `fx.inc`, `geometry_memory.py`, `gui.c`, `gx.c`, `hud.c`, `hud.py`, `lighting.inc`, `make.py`, `pairs05.inc`, `raster.c`, `raster.hpp`, `renderer.py`, `rigid05.inc`, `rigidpairs.inc`, `sim05.py`
- `wii/test/` — `check_levels.py`, `checkpairs.py`, `cost.py`, `levels.py`, `sweep.py`

</details>

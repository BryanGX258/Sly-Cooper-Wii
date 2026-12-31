<p align="center">
  <img src="media/banner.png" width="100%" alt="Sly Cooper para Wii · Proyecto de la trilogía">
</p>

<h1 align="center">Sly Cooper para Wii</h1>
<p align="center">
  <strong>Sly 1 en desarrollo</strong> &nbsp;·&nbsp; Wii / PowerPC + GX &nbsp;·&nbsp; PAL en castellano &nbsp;·&nbsp; Salida NTSC 480i
</p>
<p align="center">
  <a href="docs/BUILD.md">Compilar</a> ·
  <a href="docs/performance/">43 mapas</a> ·
  <a href="CHANGELOG.md">Historial</a> ·
  <a href="docs/reports/">Informes</a> ·
  <a href="CONTRIBUTING.md">Contribuir</a> ·
  <a href="CREDITS.md">Créditos</a>
</p>

Queremos llevar la trilogía de **Sly Cooper** de PlayStation 2 a Nintendo Wii. El proyecto usa IA como apoyo para adaptar el motor, probar cambios y estudiar dónde se pierde tiempo en cada cuadro. El objetivo es conservar la jugabilidad, la imagen y el sonido de PS2, mejorar la respuesta de los controles y aprovechar la CPU Broadway y la GPU GX de Wii.

Por ahora trabajamos exclusivamente en **Sly 1 · Sly Raccoon**. Sly 2 y Sly 3 forman parte del plan a largo plazo. Se aceptan contribuciones de código, pruebas en consola y comparaciones con PS2.

> [!IMPORTANT]
> Necesitas tu propia ISO obtenida de una copia legítima del juego. La edición probada es **SCES-50917**. Este repositorio contiene adaptaciones, herramientas e informes. No incluye una ISO, un juego instalable ni recursos extraídos del disco.

<p align="center">
  <img src="media/gunboat-graveyard.gif" width="32%" alt="The Gunboat Graveyard en Dolphin con contador de FPS">
  <img src="media/flaming-temple.gif" width="32%" alt="Flaming Temple of Flame en Dolphin con contador de FPS">
  <img src="media/sinking-peril.gif" width="32%" alt="Sinking Peril en Dolphin con contador de FPS">
</p>

<p align="center"><sub>Capturas del port en Dolphin · 3 segundos por escena · GIF a unos 12 cuadros/s · Medidor de FPS calculado sobre hasta 30 intervalos del motor. <a href="docs/performance/capturas.md">Cómo se midió</a></sub></p>

## Camino a la versión 0.6

**La versión 6 (0.6) está pendiente.** Para lanzarla queremos comprobar 60 FPS estables en todos los mapas. El objetivo de rendimiento es alcanzar **75 FPS de media por mapa** sin esperar al vídeo, para disponer de margen al volver a la salida sincronizada de Wii, de unos 59,94 Hz.

| Prueba en Dolphin | Resultado anterior · Reef | Desarrollo actual · Foam |
| --- | ---: | ---: |
| Mapas sin exceder 16,67 ms de trabajo | 39 / 43 | **39 / 43** |
| Cuadros con exceso de trabajo | 484 / 4.494 | **394 / 4.494** |
| Mapas con media de al menos 75 FPS sin espera vertical | 37 / 43 | **38 / 43** |
| Peor intervalo en la carrera por el muelle | 38,83 ms | **19,44 ms** |

En **The Gunboat Graveyard**, el juego pedía casi 1,86 MB de audio durante el recorrido de doble salto. Ahora puede preparar esa voz durante la transición. El trabajo del cuadro 90 pasó de 38,8 a 17,7 ms. La prueba del muelle mejora de 56,32 a **57,76 FPS** con sincronización. El dibujo del escenario sigue siendo el principal coste.

También se corrigió una espera de GX al dibujar varias instancias de la misma geometría. La segunda instancia puede usar un búfer temporal mientras la GPU termina de leer el primero. Se conservan los triángulos, las luces, las sombras y la salida de 640 × 480.

### Prueba más reciente · Mallas pequeñas

En [nueve ensayos de envío a GX](docs/performance/gx.md) se compararon distintos tamaños de lote. Al bajar el límite de 36 a 18 índices, coincidieron las huellas de los 552 cuadros revisados. Burning Rubber perdió capacidad sin espera vertical, así que el motor mantiene el límite de 36. El [nuevo ejecutor de pruebas](docs/BUILD.md#automatizar-la-batería-de-diez-recorridos) permite repetir las diez rutas con una sola orden y comparar alternativas sin modificar la compilación de juego.

### Mapas que aún necesitan trabajo

| Mapa | Media sin espera | Cuadros con más de 16,67 ms de trabajo al sincronizar |
| --- | ---: | ---: |
| The Gunboat Graveyard | 58,37 FPS | 349 / 478 |
| Burning Rubber | 69,34 FPS | 43 / 258 |
| Back Alley Heist | 69,42 FPS | 0 / 258 |
| Flaming Temple of Flame | 71,41 FPS | 0 / 258 |
| The Eye of the Storm | 74,21 FPS | 0 / 258 |
| Muggshot's Turf | 76,07 FPS | 1 / 258 |
| Sinking Peril | 81,83 FPS | 1 / 258 |

[**Los 43 mapas por versión**](docs/performance/#fps-de-entrada-por-versión) · [Todos los barridos en CSV](docs/performance/versiones.csv) · [Recorridos actuales](docs/performance/) · [Análisis del muelle](docs/performance/muelle.md)

Los resultados corresponden a tramos de prueba. Quedan pendientes una campaña completa con mando, las mediciones en Wii física y la comparación 1:1 con PS2. En diez escenas de la compilación actual coincidieron las 600 huellas de imagen al comparar dos rutas de cálculo. Frente a la compilación anterior hubo una diferencia en *The Eye of the Storm*, donde también cambiaron las matrices de modelo.

## Primeros pasos

1. Consulta los [requisitos de compilación](docs/BUILD.md). Prepara tu copia de **Sly Raccoon PAL** y un directorio privado fuera del repositorio.
2. Ejecuta `python -B tools/prepare_sources.py D:\SlyPrivado` desde la raíz del proyecto. La herramienta prepara las dependencias fijadas y verifica las entradas de las plantillas.
3. Sigue la guía para preparar el disco y compilar el motor localmente. Mantén los datos del juego y los ejecutables en tu equipo.

Para revisar únicamente las mediciones basta con Python y una copia del repositorio.

```powershell
python -B tools/check_performance.py
```

## Qué se conserva

| Ruta | Contenido |
| --- | --- |
| [wii/engine](wii/engine/) | Motor para Wii, dibujo GX, audio, controles, memoria y plantillas |
| [wii/disc](wii/disc/) | Herramientas para preparar la edición PAL desde tu copia |
| [wii/test](wii/test/) | Pruebas de niveles, controles, sonido, colisiones y fotogramas |
| [tools](tools/) | Preparación de dependencias y comprobación de los informes |
| [docs/reports](docs/reports/) | Auditoría gráfica, arquitectura, jugabilidad e informes históricos |

Las [seis etiquetas históricas](https://github.com/BryanGX258/Sly-Cooper-Wii/tags) recuperan los estados de código conservados desde 0.1 hasta las dos pruebas internas de 0.5. El [historial por archivo](CHANGELOG.md) explica qué se pudo recuperar. Las mediciones ausentes se muestran con un guion. Ninguna etiqueta histórica equivale a un nuevo lanzamiento.

## Créditos y aviso legal

Trabajo independiente de [BryanGX258](https://github.com/BryanGX258) y colaboradores. El motor parte de [ProjectCane](https://github.com/theclub654/ProjectCane) y [Sly1-safehouse](https://github.com/FridiNaTor1/Sly1-safehouse), con aportes de [SafeHouse](https://github.com/FridiNaTor1/SafeHouse) y [PS2-to-Wii-Recomp](https://github.com/Haisom/PS2-to-Wii-Recomp). [Créditos, revisiones y condiciones de las dependencias](CREDITS.md).

**Proyecto de aficionados sin afiliación, patrocinio ni aprobación de Nintendo, Sony, Sony Interactive Entertainment o Sucker Punch Productions.** Las marcas, personajes y obras originales pertenecen a sus respectivos titulares. Usa una copia propia y respeta las condiciones aplicables en tu jurisdicción. No compartas el disco, los datos preparados ni compilaciones que incorporen material de terceros sin permiso.

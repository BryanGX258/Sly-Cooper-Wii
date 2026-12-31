# Cómo leer los GIF de Dolphin

[Volver al proyecto](../../README.md) · [Resultados por mapa](README.md)

Las tres secuencias proceden de la salida del port en Dolphin con sincronización de vídeo. Cada GIF contiene **36 imágenes** de una ventana de unos tres segundos. Se eligió una de cada cinco capturas del emulador para mantener pequeño el archivo. Se ajustó la imagen a 4:3, se retiró la banda de diagnóstico y se colocó el medidor sobre la imagen. Los archivos son mudos.

| Escena | Prueba | Intervalo del medidor en el GIF | Lecturas |
| --- | --- | ---: | --- |
| [The Gunboat Graveyard](../../media/gunboat-graveyard.gif) | FoamPier · 0x107 | 56,1 a 59,9 FPS | [36 registros](raw/gunboat-graveyard-tracker.csv) |
| [Flaming Temple of Flame](../../media/flaming-temple.gif) | FoamLong · 0x402 | 59,9 FPS | [36 registros](raw/flaming-temple-tracker.csv) |
| [Sinking Peril](../../media/sinking-peril.gif) | FoamRisk · 0x506 | 59,9 FPS | [36 registros](raw/sinking-peril-tracker.csv) |

El gráfico superior representa la duración de los intervalos recientes. El número procede de la telemetría incrustada por el motor de pruebas. Se usa una lectura por identificador de cuadro de juego, incluso si Dolphin vuelca la misma imagen varias veces. La ventana termina en el cuadro mostrado y abarca hasta 30 intervalos. Los CSV indican cuántas lecturas válidas se recuperaron en cada posición, entre 28 y 30.

El tiempo de la banda viene truncado a décimas de milisegundo. Para estimar la media se añade media unidad de redondeo (0,05 ms). El medidor muestra `min(60000/1001, 1000/(media_ms + 0.05))`, redondeado a una décima. Por eso el contador puede permanecer en 59,9 mientras cambia el gráfico. El GIF reproduce unas 12 imágenes por segundo.

Para evaluar rendimiento se usan los contadores acumulados dentro del propio ejecutable de diagnóstico y [todas las ventanas](tramos.csv). Un fragmento corto puede ocultar picos. En Sinking Peril, por ejemplo, el medidor del GIF se mantiene en 59,9 y el recorrido completo contiene un intervalo de trabajo fuera de plazo.

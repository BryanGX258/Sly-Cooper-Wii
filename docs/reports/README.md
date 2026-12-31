# Informes históricos de Sly 1 para Wii

Los nombres **Broadway, Cut, Cove, Lamp, Wave, Reef y Foam** identifican series internas de pruebas en Dolphin. P1 y P2 fueron ensayos de la rama 0.5. Los informes conservan las medidas y los problemas conocidos en cada etapa. Los nombres de perfil, incluidos los que contienen *Release*, identifican ejecuciones locales.

[Resultados por mapa y versión](../performance/README.md) · [Última medición del muelle](../performance/muelle.md) · [Inicio del proyecto](../../README.md)

## De París a la campaña asistida

| Informe | Qué se investigó |
| --- | --- |
| [0.3 · Cargas y correcciones](PRUEBAS-03.md) | Salida de la camioneta, retratos del transmisor, sombras y memoria. Contraste de seis escenas con la revisión 0.2 y carga de 46 entradas. |
| [0.4 · La cornisa y la campaña](PRUEBAS-04.md) | Agarre tras el doble salto, tiempos de 15 escenas y recorrido de 76 llegadas mediante eventos programados. |
| [0.5 P1 y P2 · Vértices por pares](PRUEBAS-05.md) | Medición continua en los 43 mapas, pruebas largas de las cuatro entradas más pesadas y controles de aritmética. |
| [Auditoría de 102 referencias GLAD](GX-102.md) | Dependencias del enlace inicial de 0.1, agrupadas por la tarea gráfica que realizaban. Estado del enlace en P2 y diferencias visuales por comprobar. |
| [Arquitectura de PS2 y Wii](ARQUITECTURA-WII.md) | Distribución del trabajo entre procesadores, uso de memoria y sincronización de GX en la etapa Cove. |

## Cómo evolucionó el muelle

El recorrido de *The Gunboat Graveyard* empieza en el túnel, mantiene el avance y activa dos secuencias de doble salto. La columna de FPS corresponde al recorrido en movimiento con sincronización y 220 intervalos medidos. El reloj del juego sigue activo, por lo que dos ejecuciones pueden cubrir distancias distintas.

| Serie | FPS en el muelle | Aporte principal |
| --- | ---: | --- |
| [Broadway](RENDIMIENTO-INTERNO.md) | — | Mezcla estéreo, lectura de audio y copias de profundidad de los retratos. Esta serie midió entradas de mapa. |
| [Cut](RENDIMIENTO-GUNBOAT.md) | 39,45 | Primer recorrido del muelle comparado con una referencia de 37,10 FPS. Iluminación por malla y envío de índices. |
| [Cove](RENDIMIENTO-GX.md) | 42,85 | Reutilización de registros de vértice y listas de comandos GX. |
| [Lamp](RENDIMIENTO-LUCES.md) | 46,99 | Selección de luces para piezas móviles y comprobación de resultados por vértice. |
| [Wave](RENDIMIENTO-MOVIMIENTO.md) | 50,63 | Geometría con esqueleto, transmisor y separación de las secuencias aleatorias de audio y animación. |
| [Reef](RENDIMIENTO-MARGEN.md) | 56,32 | Transformaciones, caché de efectos y pruebas de capacidad sin espera de vídeo. Corrección del ancho del texto de la brújula. |
| [Foam](../performance/muelle.md) | 57,76 | Precarga de voces durante las transiciones y seguimiento del pico de trabajo. |

## Cómo comparar las cifras

- **Tramo medido.** Los ensayos cortos de P2 y posteriores usan 38 intervalos por mapa. Las repeticiones largas miden 220. El catálogo incluye 43 mapas y tres entradas auxiliares. Ni el barrido ni el recorrido asistido de la campaña acreditan una partida completa con mando.
- **Presupuesto.** Los primeros ensayos contaban cuadros de trabajo por encima de 16 ms. Cove introdujo un segundo contador a 1/60 s, unos 16,67 ms. Reef añadió el objetivo de 75 FPS de capacidad, equivalente a 13,33 ms por cuadro sin esperar al vídeo. La señal NTSC 480i sigue sincronizada a unos 59,94 campos por segundo.
- **Límites.** El tiempo de trabajo excluye la presentación final. El intervalo completo incluye las esperas que correspondan a cada prueba. Una media tampoco garantiza que todos los cuadros entren en el presupuesto. Para comparar dos filas deben coincidir el indicador, la duración del ensayo y la configuración de vídeo.
- **Fidelidad.** Las comprobaciones de vértices e imágenes contrastan rutas del propio port. La equivalencia con PS2 y el margen de CPU y GPU en una Wii física requieren mediciones independientes.

## Alcance de los ejemplos

Las órdenes conservan los nombres de los perfiles usados durante el desarrollo. Documentan el procedimiento de cada revisión. Para repetir una prueba hace falta preparar la revisión correspondiente en un entorno privado con las dependencias externas, los datos de una ISO propia de Sly Raccoon PAL SCES-50917 y un perfil aislado de Dolphin. Las pruebas de SD pueden escribir en la imagen virtual. Usa una copia dedicada y ejecuta los perfiles de uno en uno.

Los perfiles antiguos, los objetos compilados de referencia y las imágenes de disco se mantienen fuera del repositorio. Los nombres de CSV en el texto identifican mediciones locales. Para consultar las series publicadas se puede usar el [índice de rendimiento](../performance/README.md). Los enlaces al código conducen al árbol público de [adaptaciones para Wii](../../wii/), que incluye plantillas con extensión `.in`. El código posterior puede diferir del utilizado en cada ensayo.

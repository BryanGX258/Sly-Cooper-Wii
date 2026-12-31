# Envío de mallas pequeñas a GX

[Tabla completa de mapas](README.md) · [Medición anterior del muelle](muelle.md)

En la prueba de referencia, para dibujar menos de 36 índices el procesador enviaba los atributos de cada vértice a GX. Si el lote ya tiene una página de vértices válida, se puede enviar una lista de índices más corta. La cuestión es a partir de qué tamaño compensa cambiar de modo de dibujo. Los ensayos mantienen el orden de los triángulos y la resolución. El tamaño indicado cuenta índices, así que 18 corresponden a seis triángulos y 24 a ocho.

## Trabajo por cuadro con sincronización

Cada celda muestra **milisegundos de trabajo medio · cuadros que superan 16,67 ms**, de 220 intervalos por mapa. Se usó la misma secuencia de cuatro entradas en Dolphin. **107** corresponde a The Gunboat Graveyard, **201** a Muggshot's Turf, **402** a Flaming Temple of Flame y **502** a Burning Rubber. Los enlaces de la primera columna llevan a cada medición.

| Ensayo | 107 | 201 | 402 | 502 |
| --- | ---: | ---: | ---: | ---: |
| [Referencia · 36 índices](raw/FoamLong-sweep.csv) | 17,121 · 166 | 13,134 · 1 | 13,983 · 0 | 14,744 · 43 |
| [18 índices](raw/Quay18-sweep.csv) | 17,093 · 162 | 13,132 · 1 | 13,841 · 0 | 14,591 · 38 |
| [18 y niebla por caja](raw/QuayMist-sweep.csv) | 17,297 · 174 | 13,256 · 1 | 14,460 · 0 | 15,410 · 72 |
| [18 y cambio de página GX](raw/QuayGX-sweep.csv) | 17,075 · 158 | 13,082 · 1 | 13,853 · 0 | 14,746 · 45 |
| [18 y memoria temporal de colisión](raw/QuayPhys-sweep.csv) | 17,088 · 162 | 13,135 · 1 | 13,892 · 0 | 14,854 · 44 |
| [18 y cálculo por pares desde 4 vértices](raw/QuayPairs-sweep.csv) | 17,002 · 155 | 12,998 · 1 | 13,808 · 0 | 15,034 · 63 |
| [18 y cálculo por pares desde 6 vértices](raw/QuaySix-sweep.csv) | 17,042 · 157 | 13,156 · 1 | 13,851 · 0 | 14,983 · 64 |
| [24 índices](raw/JettyLong-sweep.csv) | 17,085 · 162 | 13,189 · 1 | 13,940 · 0 | 14,665 · 40 |
| [18 solo en páginas limpias](raw/MoorLong-sweep.csv) | 17,133 · 166 | 13,256 · 1 | 13,933 · 0 | 15,002 · 62 |
| [12 índices](raw/BeaconLong-sweep.csv) | 17,088 · 160 | 13,152 · 1 | 13,828 · 0 | 15,207 · 68 |

La reducción del mínimo de vértices para el cálculo por pares dio el menor tiempo medio en 107 con cuatro vértices, pero 502 pasó de 43 a 63 excesos. También se ensayó omitir la niebla cuando la caja completa de la malla estaba dentro de la distancia inicial, mantener el paso de los atributos entre páginas GX junto con una tabla de listas mayor y reutilizar memoria para consultas de colisión. Ninguna de esas tres variantes mejoró de forma conjunta los cuatro recorridos. Se retiraron del código activo. Moor solo rebajó el mínimo cuando los vértices ya se habían enviado y la página estaba limpia. Las páginas modificadas mantuvieron el mínimo de 36.

## Capacidad sin espera vertical

Las cifras son FPS calculados con la duración completa de cada intervalo, incluida la espera de GX. El motor sigue usando su reloj normal. Como el tiempo transcurrido afecta a la simulación, los vehículos y la cámara pueden cambiar de posición entre pruebas. Una sola media no permite atribuir una diferencia pequeña exclusivamente al código.

| Ensayo | 107 | 201 | 402 | 502 |
| --- | ---: | ---: | ---: | ---: |
| [36 índices](raw/FoamCapLong-capacity.csv) | 58,37 | 76,03 | 71,25 | 68,62 |
| [18 índices](raw/QuayCapLong-capacity.csv) | 58,46 | 75,86 | 71,77 | 65,99 |
| [24 índices](raw/JettyCapLong-capacity.csv) | 58,37 | 75,75 | 71,49 | 67,50 |
| [18 solo en páginas limpias](raw/MoorCapLong-capacity.csv) | 58,32 | 75,33 | 71,32 | 67,30 |
| [12 índices](raw/BeaconCapLong-capacity.csv) | 58,43 | 75,91 | 71,82 | 66,66 |

En el ensayo de 18 índices, Burning Rubber mejoró al sincronizar y perdió rendimiento en la medición sin espera. En la comparación de las entradas sincronizadas se pudieron emparejar [863 capturas por índice de cuadro](raw/FoamLong-vs-Quay18-windows.csv) y [205 en la carrera con doble salto](raw/FoamPier-vs-QuayPier-windows.csv). Las mediciones de trabajo de las tablas usan los contadores acumulados en el propio port.

## Carrera por el muelle

| Medición de 220 intervalos | Referencia · 36 | Ensayo · 18 |
| --- | ---: | ---: |
| FPS con sincronización | [57,76](raw/FoamPier-sweep.csv) | [57,85](raw/QuayPier-sweep.csv) |
| Trabajo medio | 17,23 ms | 17,21 ms |
| Peor intervalo | 19,44 ms | 19,35 ms |
| Cuadros fuera de 16,67 ms de trabajo | 164 | 164 |
| FPS sin espera de vídeo | [58,06](raw/FoamCapPier-capacity.csv) | [58,15](raw/QuayCapPier-capacity.csv) |

**Decisión.** El motor normal conserva el umbral de 36 índices. A 18 se aprecia una mejora pequeña en la media de la carrera, sin reducir la cantidad de cuadros tardíos. Con los tres límites inferiores probados, Burning Rubber pierde capacidad sin espera vertical. Estas pruebas parciales se mantienen separadas del resultado completo de los 43 mapas. La versión 0.6 sigue pendiente.

## Comparación de imagen

A reloj fijo coincidieron las huellas del búfer de imagen de **360 de 360 cuadros** de seis mapas y de **192 de 192** en la carrera por el muelle. La prueba alternó el mínimo de 36 y el de 18 con el mismo ejecutable para cada recorrido. En los 487 cuadros cuya telemetría de entrada se pudo leer en ambas capturas también coincidieron la cámara, las matrices y la cantidad de lotes. [Resultados por mapa](raw/Quay-XFB.csv).

Se compararon dos rutas del port. La prueba no certifica la equivalencia visual con PS2 ni resuelve la diferencia anterior en The Eye of the Storm entre Reef y Foam.

## Repetir el ensayo

El modo de diagnóstico acepta `--index-min 12`, `18`, `24` o `36`. En las pruebas de tiempo genera un objeto de renderizado independiente y lo enlaza solo en `levelscan.dol`. En los tres ensayos con mínimo constante, la comparación local de cada ejecutable de cuatro entradas con su referencia de 36 mostró seis bytes diferentes, correspondientes a los comparadores del límite. Tras separar el diagnóstico se volvieron a generar la referencia y la variante de 18. Ambas coincidieron byte por byte con los ejecutables de prueba usados para sus respectivas mediciones de cuatro entradas. Los ejecutables se mantienen fuera del repositorio.

Desde la carpeta privada ya [preparada para Dolphin](../BUILD.md) se puede reproducir la prueba de 18 índices. Usa nombres de perfil nuevos y una tarjeta virtual de pruebas.

```powershell
python -B wii/test/levels.py --sweep --index-min 18
python -B wii/test/check_levels.py Prueba18 --ids 0x107 0x201 0x402 0x502 --frames 246 --limit 270
python -B wii/test/sweep.py Prueba18 246
python -B wii/test/levels.py --sweep --capacity --index-min 18
python -B wii/test/check_levels.py Prueba18Cap --capacity --ids 0x107 0x201 0x402 0x502 --frames 246 --limit 270
python -B wii/test/capacity.py Prueba18Cap 246
```

Para aislar la imagen de la velocidad, el siguiente par usa el mismo código, con dos valores del mínimo seleccionados al arrancar. Con `--index-min` y `--dual` juntos, el modo `direct` activa la referencia de 36. El modo normal de esa prueba usa el mínimo solicitado. Sin `--index-min`, el diagnóstico anterior conserva su significado.

```powershell
python -B wii/test/levels.py --dual --lockstep --xfb --inputs --index-min 18
python -B wii/test/check_levels.py Visual36 --mode direct --ids 0x107 0x201 0x402 0x502 0x506 0x108 --frames 60 --limit 270
python -B wii/test/check_levels.py Visual18 --ids 0x107 0x201 0x402 0x502 0x506 0x108 --frames 60 --limit 270
python -B wii/test/checkxfb.py Visual36 Visual18 --frames 60 --inputs
```

Para la carrera añade `--run-in` a la compilación de imagen, usa únicamente `--ids 0x107`, cambia los nombres de ambos perfiles y selecciona 192 cuadros en los tres comandos siguientes. El reloj fijo de esta prueba no se usa para publicar FPS.

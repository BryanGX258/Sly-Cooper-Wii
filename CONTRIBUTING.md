# Cómo colaborar

El trabajo activo se limita a **Sly 1 PAL SCES-50917 en castellano**. Las contribuciones a motor, pruebas, documentación y accesibilidad de los controles son bienvenidas. Para proponer un cambio abre una incidencia o una solicitud de incorporación con un objetivo concreto.

## Informar de un fallo

- Indica la revisión de Git, el mapa, el punto de partida, las acciones y el resultado esperado en PS2. Distingue una partida con mando de un recorrido de diagnóstico.
- En consola indica modelo de Wii, cable, modo de vídeo, mando y almacenamiento. En Dolphin indica versión, backend, resolución, reloj emulado y configuración de sincronización.
- Para tiempos aporta la duración medida, los cuadros fuera de 16,67 ms y el peor intervalo. Si pruebas sin sincronización, separa esos datos de la salida a 59,94 Hz.
- Elimina nombres de usuario, rutas privadas y credenciales de cualquier registro. No adjuntes discos, partidas, ejecutables ni archivos extraídos.

## Modificar el port

1. Crea una rama desde `main` y [prepara un directorio privado](docs/BUILD.md). Mantén los árboles externos y todo lo que genere la compilación fuera de Git.
2. Edita la adaptación en `wii/`. En archivos `*.in`, conserva las referencias `@@local_N@@` a material que se completa en el equipo del usuario. No reemplaces una plantilla por la copia generada.
3. Prueba la misma entrada, duración y modo de vídeo antes y después. Describe cambios de memoria y tiempo de carga, además de FPS. Para comparar imágenes, usa reloj fijo y registra si cambiaron cámara o matrices.
4. Revisa `git diff --cached` antes de enviar. Aporta solo cambios que tengas derecho a compartir. Cita la procedencia, revisión y condiciones de cada dependencia nueva.

## Criterios de rendimiento

La prioridad es el muelle de The Gunboat Graveyard y los picos en Burning Rubber, Muggshot's Turf y Sinking Peril. También se busca margen en The Eye of the Storm, Back Alley Heist y Flaming Temple of Flame. Conserva geometría, movimiento, física, luces, sombras, música y controles. Documenta las diferencias visuales con PS2 aunque el cambio mejore el tiempo medio.

La publicación de **0.6** depende de demostrar 60 FPS estables en todos los mapas. El objetivo adicional es 75 FPS de media por mapa sin la espera de vídeo. El [verificador](tools/check_performance.py) sirve para detectar fallos de las muestras guardadas. Antes de un lanzamiento también hay que recorrer de forma sostenida los tramos difíciles, revisar la campaña con mando y evaluar la consola real. Una prueba breve de carga no demuestra la estabilidad de todo un nivel.

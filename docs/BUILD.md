# Preparar tu copia de Sly 1 para Wii

[Inicio](../README.md) · [Procedencia de las fuentes](../CREDITS.md) · [Mediciones](performance/README.md)

La rama de desarrollo está preparada para Windows de 64 bits. Usa una ISO personal de **Sly Raccoon para PS2, PAL SCES-50917**. La conversión conserva el castellano y el port presenta vídeo Wii NTSC 480i a 640 × 480. Otras ediciones del disco quedan por comprobar.

## Entorno

- Git con soporte para descarga parcial, PowerShell 7 (`pwsh`) y Python 3.12 o posterior.
- Zig 0.14.1 para compilar los dos conversores de PC.
- devkitPro con devkitPPC, libogc y `tools/bin/elf2dol.exe`. Las pruebas de compilación se hicieron con GCC de PowerPC 16.2.
- Para las pruebas con emulador, Dolphin de 64 bits, Pillow y NumPy. Reserva espacio adicional para una SD virtual de 4 GiB y para las capturas.
- Un directorio privado nuevo, de ruta corta, sin sincronización pública. Conserva una copia de tus partidas.

Los ejemplos usan PowerShell. Cambia las rutas de ejemplo por las de tu equipo y detente si un comando falla. Emplea la configuración normal de Python, con sus comprobaciones activas.

## 1 · Preparar las fuentes

```powershell
git clone https://github.com/BryanGX258/Sly-Cooper-Wii.git
Set-Location Sly-Cooper-Wii
python -B tools/prepare_sources.py D:\SlyPrivado
python -B tools/materialize.py D:\SlyPrivado --check
```

El directorio de destino tiene que estar **fuera de este repositorio** y se crea durante la preparación. [prepare_sources.py](../tools/prepare_sources.py) obtiene únicamente dependencias de desarrollo desde sus repositorios y el archivo fuente de libmpeg2. Fija las revisiones Git y comprueba las descargas individuales con SHA-256.

[materialize.py](../tools/materialize.py) verifica los fragmentos locales indicados en [local-inputs.json](../tools/local-inputs.json) y completa las plantillas `*.in`. En la revisión actual se comprueban 29 entradas locales para preparar 113 archivos. Si cambia una referencia o existe un archivo incompatible, usa una carpeta nueva y revisa la diferencia antes de seguir.

## 2 · Preparar los datos desde tu ISO

```powershell
Set-Location D:\SlyPrivado
$env:ZIG = 'D:\Herramientas\zig\zig.exe'
$env:DEVKITPRO = 'C:\devkitPro'
$env:SLY_ISO = 'D:\MisDiscos\Sly Raccoon.iso'

python -B wii/disc/prepare.py
python -B wii/disc/layout.py
```

La primera herramienta compila PalExtractor y BrxRebuilder, lee tu disco y prepara 46 entradas de mapas y pantallas. La segunda valida los archivos y prepara `wii/disc/runtime/`. Haz este paso **antes** de compilar el motor para que el generador pueda identificar las voces grandes que conviene precargar. Conserva los archivos de datos y manifiestos en el directorio privado.

## 3 · Compilar localmente

```powershell
python -B wii/engine/make.py --all
python -B wii/engine/link.py
python -B wii/engine/audit_gx.py
```

La compilación crea los objetos en `wii/engine/out/`. El enlace produce `game.dol` para uso local. La auditoría revisa las dependencias de la antigua interfaz gráfica de PC. La comprobación de símbolos no garantiza que se reproduzcan todos los efectos de PS2.

Para una prueba personal, usa una SD o unidad USB FAT32. Copia el **contenido** de `wii/disc/runtime/` en `apps/sly1/` y añade `game.dol` con el nombre `boot.dol`. En esa carpeta deben quedar juntos `boot.dol`, `Worlds`, `Cutscenes`, `extraction_manifest.json` y las demás carpetas de datos. Respalda de antemano cualquier instalación y partida existente. El ejecutable requiere los datos en el dispositivo.

## 4 · Repetir la prueba del muelle en Dolphin

La medición necesita una copia independiente de Dolphin. En el ejemplo, `D:\PruebasDolphin` contiene `Dolphin-x64\Dolphin.exe`, `User\Config\` y `User\Wii\shared2\sys\SYSCONF`. Inicializa ese perfil de pruebas antes de empezar. El lanzador copia sus ajustes y crea un perfil por nombre de prueba.

Para el volcado usado en esta serie, activa `DumpFrames = True` en la sección `[Movie]` de Dolphin.ini y `DumpFramesAsImages = True` en `[Settings]` de GFX.ini. En `[Hacks]` se usaron `XFBToTextureEnable = False` y `ForceProgressive = False`. Se empleó el backend D3D y reloj emulado normal. No uses una SD de partidas para el diagnóstico. El lanzador permite escribir en la imagen virtual privada.

```powershell
$env:SLY_DOLPHIN = 'D:\PruebasDolphin'
python -m pip install Pillow numpy
python -B wii/test/sd.py
python -B wii/test/levels.py --sweep --run-in
python -B wii/test/check_levels.py LocalPier --ids 0x107 --frames 246
python -B wii/test/sweep.py LocalPier 246
```

La imagen `wii/test/card/sd.raw` se prepara una sola vez a partir del inventario local. Cada invocación de `check_levels.py` necesita un nombre nuevo. Las pruebas generan un ejecutable `levelscan.dol` aparte y graban perfiles en `wii/test/User-*`. El modo rápido de Dolphin permite ejecutar la prueba sin limitar la velocidad del PC. El motor mide intervalos según el reloj emulado.

Para medir capacidad sin espera vertical, conserva el mismo recorrido y añade la opción de capacidad a la compilación y al lanzador.

```powershell
python -B wii/test/levels.py --sweep --run-in --capacity
python -B wii/test/check_levels.py LocalCapPier --capacity --ids 0x107 --frames 246
python -B wii/test/capacity.py LocalCapPier 246
```

Los CSV quedan en `wii/engine/out/`. Para medir las entradas de los 43 mapas y tres pantallas auxiliares, omite `--run-in` y `--ids 0x107` y emplea 64 cuadros en el lanzador y en el análisis. El [informe técnico](performance/muelle.md) detalla los demás tramos y los límites de las pruebas.

## Automatizar la batería de diez recorridos

Con la copia privada ya preparada, el motor compilado, la imagen de **pruebas** creada y Dolphin configurado como en la sección anterior, vuelve a la raíz del repositorio público. [run_benchmarks.py](../tools/run_benchmarks.py) ejecuta las cinco rutas sincronizadas y las cinco sin espera de vídeo.

```powershell
python -B tools/run_benchmarks.py D:\SlyPrivado Lote01 --plan
python -B tools/run_benchmarks.py D:\SlyPrivado Lote01
python -B tools/run_benchmarks.py D:\SlyPrivado Lote01 --verify-only --require-60 --require-75
```

- `--plan` permite revisar las 24 órdenes sin iniciar la compilación ni Dolphin. Quita esa opción para ejecutar el plan.
- Usa un prefijo nuevo para cada prueba. La herramienta rehúsa reemplazar tablas, ejecutables de perfiles o carpetas de usuario ya existentes. Los compiladores de diagnóstico sí reutilizan objetos temporales. Ejecuta una sola batería a la vez.
- `--verify-only` comprueba diez CSV existentes en el espacio privado. Valida las escenas, los conteos, las columnas y la relación entre duración y FPS. Se exigen 4.494 intervalos por serie. Los parámetros `--require-60` y `--require-75` hacen fallar el control de rendimiento si se incumple el objetivo indicado.
- La opción `--index-min 18` permite probar el [envío de mallas pequeñas](performance/gx.md) en un objeto de diagnóstico independiente. También admite 12, 24 y 36. Usa una copia privada preparada con la revisión que incluya esta opción. Conserva el prefijo y el comando junto con las condiciones de cada prueba.

La batería genera datos privados de desarrollo. Ninguna opción crea un lanzamiento o sube archivos.

## Revisar los resultados publicados sin compilar

Desde la raíz del repositorio público se puede volver a calcular el informe sin ISO, emulador ni paquetes adicionales.

```powershell
python -B tools/check_performance.py
python -B tools/check_performance.py --require-60
python -B tools/check_performance.py --require-75
```

El primer comando valida las tablas. Los otros dos devuelven código 1 mientras haya intervalos fuera del presupuesto de trabajo o mapas por debajo de la media solicitada, respectivamente. Los registros resumidos permiten comprobar la aritmética. Los archivos de captura completos, los datos del juego y los binarios se mantienen fuera del repositorio.

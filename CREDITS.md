# Créditos y procedencia

Proyecto independiente de [BryanGX258](https://github.com/BryanGX258) para Wii, desarrollado con asistencia de IA. El trabajo de este repositorio reúne los adaptadores de plataforma, las herramientas de preparación local, las pruebas y los informes recuperados. Las revisiones de referencia se fijan para que otra persona pueda comprobar de dónde viene cada parte.

## Motor y herramientas

| Proyecto y autores | Aportación y procedencia |
| --- | --- |
| [ProjectCane](https://github.com/theclub654/ProjectCane) y sus colaboradores | Port de PC en el que se basa la cadena de adaptaciones. El árbol concreto de esta prueba procede de la siguiente bifurcación. |
| [FridiNaTor1 y colaboradores de Sly1-safehouse](https://github.com/FridiNaTor1/Sly1-safehouse/tree/7d4e9efa2732cc92f8b8c7154998551fbf32418e) | Motor de un jugador, cabeceras, bibliotecas de desarrollo y conversores PAL de NativeTools. Se necesitan localmente en `src/`. |
| [FridiNaTor1 y colaboradores de SafeHouse](https://github.com/FridiNaTor1/SafeHouse/tree/b86f42d4d6c3eed6e595ad16b5cba45f3af15e12/platform/switch) | Referencia de integración. El mezclador usa como entradas locales `audio_switch.cpp` y `audio_switch.h` de esta revisión. La adaptación para Wii sustituye la salida de audio y la sincronización. |
| [Haisom y colaboradores de PS2-to-Wii-Recomp](https://github.com/Haisom/PS2-to-Wii-Recomp/tree/ad4d323b7abdcfaca32b7ecc72d9aca034ebf553) | Módulo `wii-input` para el mando. [Licencia MIT](https://github.com/Haisom/PS2-to-Wii-Recomp/blob/ad4d323b7abdcfaca32b7ecc72d9aca034ebf553/LICENSE) y [avisos de terceros](https://github.com/Haisom/PS2-to-Wii-Recomp/blob/ad4d323b7abdcfaca32b7ecc72d9aca034ebf553/THIRD_PARTY_NOTICES.md). Este port compila el motor en C++ para PowerPC. |
| [libfat y devkitPro](https://github.com/devkitPro/libfat/tree/154f7829d43421754085877d533d66743d42619a) | Acceso a archivos FAT. Michael “Chishm” Chisholm y colaboradores. Consúltese el aviso de cada archivo. |
| [libmpeg2 0.5.1](https://libmpeg2.sourceforge.io/) | Vídeo MPEG-2. Aaron Holtzman, Michel Lespinasse y colaboradores. El paquete de fuentes incluye AUTHORS y COPYING con la GPL. [Archivo de código fuente](https://deb.debian.org/debian/pool/main/m/mpeg2dec/mpeg2dec_0.5.1.orig.tar.gz). |
| [devkitPPC](https://devkitpro.org/), [libogc](https://github.com/devkitPro/libogc) y [Zig](https://ziglang.org/) | Compilación cruzada, servicios de la consola y compilación de los conversores de PC. |
| [Dolphin](https://github.com/dolphin-emu/dolphin), [Pillow](https://python-pillow.org/) y [NumPy](https://numpy.org/) | Ejecución de pruebas, lectura de la telemetría, comprobaciones de imágenes y análisis del audio. |
| [Project Liberty PS2 Builder](https://github.com/projectlibertyps2/ProjectLiberty-PS2-Builder) | Inspiración para la presentación del README y la separación entre el proyecto público y la copia privada. |

## Derechos y límites de distribución

*Sly Cooper* fue creado por Sucker Punch Productions. Los personajes, marcas, código y recursos originales pertenecen a sus respectivos titulares. Las capturas de Dolphin son demostraciones del trabajo técnico, sin audio. No se concede una licencia sobre ellas ni sobre el juego.

Este proyecto de aficionados no está asociado con Nintendo, Sony, Sony Interactive Entertainment ni Sucker Punch Productions. Ninguna de estas empresas ha patrocinado, aprobado ni respaldado el proyecto.

Las dependencias conservan sus condiciones respectivas. Aquí se publican adaptaciones e instrucciones, sin incorporar los árboles externos ni asignarles una licencia nueva. No se ha identificado una licencia general de redistribución en las revisiones usadas de los dos proyectos de FridiNaTor1. Por eso se mantienen como entradas externas. No se presupone permiso para redistribuir el resultado de la compilación. Consulta las [orientaciones de GitHub sobre licencias](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) y los avisos originales de cada dependencia.

Los datos se preparan en privado a partir de tu propia copia del juego. No subas imágenes de disco, ejecutables, conversiones, canciones, modelos, vídeos, partidas ni carpetas de trabajo a este repositorio. Las incidencias y contribuciones deben limitarse a material que tengas derecho a compartir.

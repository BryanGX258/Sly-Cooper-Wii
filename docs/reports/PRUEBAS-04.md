# Sly Raccoon Wii 0.4 · Pruebas de desarrollo

> **Archivo histórico · Pruebas de 0.4.** Bench03Full y Bench04SD comparan 15 entradas. Events04SD prueba la progresión mediante eventos asistidos.
>
> [Índice de informes](README.md) · [Rendimiento por mapa](../performance/README.md)

La 0.4 corrige el agarre en la cornisa del túnel y reduce el tiempo de procesado en los 15 inicios de escena medidos. La ruta asistida activó el final. Estas pruebas se hicieron en Dolphin con los datos de la ISO PAL SCES-50917. Falta validar la experiencia de juego en una Wii física y comparar imagen y controles con una PS2.

Las mediciones se hicieron en ejecutables de diagnóstico separados. La [auditoría GX de P2](GX-102.md) documenta el estado de las referencias gráficas en una revisión posterior.

El ejecutable de la SD arrancó en el perfil SD04Release. Se comprobó la entrada desde la pantalla de inicio de París y se vieron los retratos de Sly y Bentley en el transmisor, con subtítulos en castellano. Los 1.521 archivos de datos coincidieron por SHA-256 con los de 0.3.

## La cornisa del primer mundo

En *Prowling the Grounds*, tras la primera llave, el segundo salto se ejecutaba. El motor podía resolver el contacto de Sly con la pared sin notificar un choque de arista. En el descenso del caso reproducido, el cuerpo estaba a unas 50 unidades de la pared y la arista quedaba 32 unidades por encima del centro. El desplazamiento de la pose colgada era de 37 unidades y el alcance vertical era de 25. El paso anterior al contacto era decisivo.

La corrección mantiene la prioridad del detector original. Comprueba las dos listas de aristas de la superficie y, para una colisión del propio cuerpo con una pared fija al descender, comprueba si el agarre cruzó el borde superior de esa misma cara en el último paso de física. Usa el contacto real y la velocidad de aproximación hacia la cara. También comprueba las restricciones del objeto, la normal y el espacio libre para subir. Si se cumplen, activa el estado de agarre del juego. No se modifican la gravedad, el impulso, el modelo del nivel ni el alcance para un mundo concreto.

La prueba fija el punto de partida una sola vez, carga la zona 0x101 con una llave y la entrada 445, y después simula la palanca y A. La segunda pulsación se programa a los 305 ms, con la precisión del paso de simulación. Una vez colgado, pulsa A de nuevo.

| Prueba | Resultado observado |
|---|---|
| Antes del ajuste, misma carrera y botones | Segundo salto y caída. Acaba abajo con altura 995. |
| 0.4, misma carrera y botones | Agarre entre los pasos 191 y 196, salida del borde y carrera por arriba. Altura final 1296. |
| Dos pasos más de simulación antes del primer salto, segundo botón a 305 ms | Se agarra y sube. |
| Cuatro pasos más antes del primer salto, segundo botón a 265 ms | Se agarra y sube. |
| Carrera original, segunda pulsación a 355 ms | El centro de Sly llega a una altura de 1192, insuficiente para esa arista. Cae al pie del muro. |
| Doble salto demasiado pronto | Queda abajo, sin agarre. |
| Doble salto hacia la pared lateral | Colisión con la pared, sin agarre. |

Los tiempos indicados son los solicitados por la prueba. Sirven para repetir el ensayo y varían con el punto de despegue. No hace falta cronometrar las pulsaciones en la consola. La prueba de referencia se registró a 30 cuadros por segundo en el emulador.

## Coste de cada cuadro

Se compararon los perfiles Bench03Full y Bench04SD. En cada escena se ejecutaron hasta 72 cuadros y se emparejaron los índices disponibles del 18 al 69. La lectura procede del reloj emulado de PowerPC, desde la actualización de entrada hasta antes de presentar la imagen. Incluye simulación, preparación, dibujo e interfaz. Excluye la espera final del vídeo. La mediana de las 15 reducciones relativas fue del **13,2 %**. Una cifra menor en milisegundos es mejor. Esta medida no representa los FPS en consola ni garantiza un ritmo constante al avanzar por un nivel.

| Escena | Pares | 0.3 en ms | 0.4 en ms | Reducción |
|---|---:|---:|---:|---:|
| Paris, France | 49 | 28,50 | 25,20 | 11,58 % |
| A Stealthy Approach | 40 | 17,00 | 11,70 | 31,18 % |
| Prowling the Grounds | 52 | 31,00 | 25,35 | 18,23 % |
| Into the Machine | 52 | 31,15 | 27,05 | 13,16 % |
| The Gunboat Graveyard | 52 | 69,65 | 67,15 | 3,59 % |
| Muggshot's Turf | 52 | 57,00 | 49,05 | 13,95 % |
| Two to Tango | 52 | 28,25 | 25,25 | 10,62 % |
| The Swamp's Dark Center | 52 | 43,20 | 29,85 | 30,90 % |
| The Lair of the Beast | 52 | 45,60 | 29,00 | 36,40 % |
| Flaming Temple of Flame | 52 | 52,55 | 48,35 | 7,99 % |
| The King of the Hill | 52 | 40,15 | 35,50 | 11,58 % |
| Duel by the Dragon | 52 | 34,20 | 29,50 | 13,74 % |
| Burning Rubber | 52 | 49,10 | 43,20 | 12,02 % |
| Sinking Peril | 52 | 39,10 | 33,65 | 13,94 % |
| A Strange Reunion | 52 | 29,05 | 27,00 | 7,06 % |

La zona del cañonero sigue siendo la más costosa de la muestra. El presupuesto de 33,3 ms de un cuadro a 30 FPS se supera ya antes de presentar la imagen en varias zonas. Se conserva el detalle de las mallas. Faltan comparativas de color, niebla, materiales y sombras con la consola original.

## Campaña asistida en orden

El perfil Events04SD ejecutó una ruta sin reiniciar el motor. Se comprobaron 76 llegadas, con 46 escenas distintas, entre ellas la presentación, París y el escondite. El registro enlaza cada destino con el identificador realmente cargado a continuación. Se contabilizaron 28 llaves y los cinco eventos de derrota. El motor indicó final desbloqueado y 66 % de progreso en la partida de prueba. Quedan objetivos opcionales.

El programa de pruebas omite los vídeos y acorta los fundidos. Activa la recogida de llaves y la derrota de los jefes mediante sus objetos, activa las torretas de Murray, y marca las cerraduras cuando se cumple su requisito de llaves. Hay 38 activaciones de salida, 23 transiciones mediante la salida del escenario sin completar su aproximación, 13 destinos programados por el ensayo y un evento de final. El retorno desde Bentley pasa por la misión de rescate. Ningún cambio necesitó recargar directamente un destino incorrecto.

Esta prueba detecta fallos de carga y progreso del motor. No demuestra que se puedan recorrer todas las rutas con el mando, ganar cada combate o carrera, ni que funcionen todas las conversaciones, muertes, partidas guardadas y escenas de vídeo. Los atajos del ensayo se limitaron al diagnóstico.

| Paso | ID | Escena cargada | Objetivo activado | Vía al siguiente destino |
|---:|---|---|---|---|
| 1 | 002 | Splash | — | Salida asistida |
| 2 | 003 | Paris, France | — | Destino programado |
| 3 | 004 | The Hideout | — | Destino programado |
| 4 | 100 | A Stealthy Approach | Llave 1/7 | Salida asistida |
| 5 | 101 | Prowling the Grounds | — | Activación |
| 6 | 102 | High Class Heist | Llave 2/7 | Activación |
| 7 | 101 | Prowling the Grounds | — | Salida asistida |
| 8 | 103 | Into the Machine | Llave 3/7 | Activación |
| 9 | 101 | Prowling the Grounds | — | Activación |
| 10 | 104 | A Cunning Disguise | Llave 4/7 | Activación |
| 11 | 101 | Prowling the Grounds | — | Activación |
| 12 | 105 | The Fire Down Below | Llave 5/7 | Salida asistida |
| 13 | 101 | Prowling the Grounds | — | Salida asistida |
| 14 | 106 | Treasure in the Depths | Llave 6/7 | Activación |
| 15 | 101 | Prowling the Grounds | — | Activación |
| 16 | 107 | The Gunboat Graveyard | Llave 7/7 | Activación |
| 17 | 101 | Prowling the Grounds | — | Destino programado |
| 18 | 108 | The Eye of the Storm | Jefe | Destino programado |
| 19 | 004 | The Hideout | — | Destino programado |
| 20 | 200 | A Rocky Start | Llave 1/7 | Salida asistida |
| 21 | 201 | Muggshot's Turf | — | Salida asistida |
| 22 | 202 | Boneyard Casino | Llave 2/7 | Activación |
| 23 | 201 | Muggshot's Turf | — | Activación |
| 24 | 203 | Murray's Big Gamble | Llave 3/7 | Activación |
| 25 | 201 | Muggshot's Turf | — | Salida asistida |
| 26 | 204 | At the Dog Track | Llave 4/7 | Activación |
| 27 | 201 | Muggshot's Turf | — | Salida asistida |
| 28 | 205 | Two to Tango | Llave 5/7 | Activación |
| 29 | 201 | Muggshot's Turf | — | Salida asistida |
| 30 | 206 | Straight to the Top | Llave 6/7 | Destino programado |
| 31 | 201 | Muggshot's Turf | — | Salida asistida |
| 32 | 207 | Back Alley Heist | Llave 7/7 | Activación |
| 33 | 201 | Muggshot's Turf | — | Salida asistida |
| 34 | 208 | Last Call | Jefe | Destino programado |
| 35 | 004 | The Hideout | — | Destino programado |
| 36 | 300 | The Dread Swamp Path | Llave 1/7 | Salida asistida |
| 37 | 301 | The Swamp's Dark Center | — | Salida asistida |
| 38 | 302 | The Lair of the Beast | Llave 2/7 | Activación |
| 39 | 301 | The Swamp's Dark Center | — | Salida asistida |
| 40 | 303 | A Grave Undertaking | Llave 3/7 | Activación |
| 41 | 301 | The Swamp's Dark Center | — | Salida asistida |
| 42 | 304 | Piranha Lake | Llave 4/7 | Activación |
| 43 | 301 | The Swamp's Dark Center | — | Salida asistida |
| 44 | 305 | Descent into Danger | Llave 5/7 | Activación |
| 45 | 301 | The Swamp's Dark Center | — | Activación |
| 46 | 306 | A Ghastly Voyage | Llave 6/7 | Activación |
| 47 | 301 | The Swamp's Dark Center | — | Salida asistida |
| 48 | 307 | Down Home Cooking | Llave 7/7 | Activación |
| 49 | 301 | The Swamp's Dark Center | — | Destino programado |
| 50 | 308 | A Deadly Dance | Jefe | Destino programado |
| 51 | 004 | The Hideout | — | Destino programado |
| 52 | 400 | A Perilous Ascent | Llave 1/7 | Salida asistida |
| 53 | 401 | Inside the Stronghold | — | Activación |
| 54 | 402 | Flaming Temple of Flame | Llave 2/7 | Salida asistida |
| 55 | 401 | Inside the Stronghold | — | Activación |
| 56 | 403 | The Unseen Foe | Llave 3/7 | Activación |
| 57 | 401 | Inside the Stronghold | — | Activación |
| 58 | 404 | The King of the Hill | Llave 4/7 | Activación |
| 59 | 401 | Inside the Stronghold | — | Salida asistida |
| 60 | 405 | Rapid Fire Assault | Llave 5/7 | Activación |
| 61 | 401 | Inside the Stronghold | — | Activación |
| 62 | 406 | Duel by the Dragon | Llave 6/7 | Activación |
| 63 | 401 | Inside the Stronghold | — | Activación |
| 64 | 407 | A Desperate Race | Llave 7/7 | Activación |
| 65 | 401 | Inside the Stronghold | — | Activación |
| 66 | 408 | Flame Fu! | Jefe | Activación |
| 67 | 004 | The Hideout | — | Destino programado |
| 68 | 500 | A Hazardous Path | — | Activación |
| 69 | 502 | Burning Rubber | — | Destino programado |
| 70 | 503 | A Daring Rescue | — | Activación |
| 71 | 504 | Bentley Comes Through | — | Activación |
| 72 | 503 | A Daring Rescue | — | Salida asistida |
| 73 | 505 | A Temporary Truce | — | Activación |
| 74 | 506 | Sinking Peril | — | Salida asistida |
| 75 | 508 | A Strange Reunion | Jefe | Final |
| 76 | 004 | The Hideout | — | Fin de prueba |

## Procedimiento registrado en 0.4

La prueba se ejecutaba desde la raíz de la compilación privada de 0.4, con un perfil aislado de Dolphin en Windows y una imagen SD de prueba en `wii/test/card/sd.raw`. La variable `SLY_DOLPHIN` apuntaba al directorio con `Dolphin-x64` y `User/Config`. Se usaron PowerShell 7, Python y Pillow. Cada ensayo requería un nombre de perfil nuevo y acceso exclusivo a la tarjeta de prueba.

> Las órdenes reflejan el entorno privado de aquella revisión. Los perfiles, objetos compilados y datos del disco se generan localmente. Consulta el [alcance de los ejemplos](README.md#alcance-de-los-ejemplos) antes de usarlos.

```powershell
python -B wii/test/levels.py
python -B wii/test/jump_test.py Borde -15657 -12027 665 15708 156 305 445 --frames 242
python -B wii/test/jump_test.py Pared -15657 -12027 665 15708 142 305 445 --turn 147 31416 --frames 232
python -B wii/test/jump_test.py Bajo -15657 -12027 665 15708 144 300 445 --frames 232
python -B wii/test/grip_check.py catch=Borde miss=Pared miss=Bajo
python -B wii/test/check_levels.py Muestra04 --ids 256 257 263 513 1026 3 769 1028 1282 1286 1288 259 517 770 1030 --frames 72
python -B wii/test/levels.py --campaign
python -B wii/test/campaign.py Ruta04
```

El registro de campaña queda en `wii/engine/out/Ruta04-events.csv`. Para comparar dos perfiles de medición ya existentes se usa `python -B wii/test/compare.py Muestra03 Muestra04`. No copies los DOL de pruebas en tu SD de juego.

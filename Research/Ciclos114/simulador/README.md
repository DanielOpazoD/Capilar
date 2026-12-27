# Bancos sintéticos de Capilar 114 a 118

El [protocolo](../Protocolo.md) reserva la confirmación y los dos retos para después de fijar el lector. Se estudian manos distintas de las anteriores con el [simulador 82](../../Invariancia82/simulador/README.md). Las semillas, claves y huellas SHA-256 se cotejan con los manifiestos anteriores, sin consultar la reserva 2.1.5. Aquí no se ajustan umbrales ni se comparan resultados de tiempos predichos. La unidad de remuestreo es la mano.

| Uso | Lote | Semillas | Manos | Videos |
|---|---|---|---:|---:|
| Confirmación | 119 | 5200001–5200048 en prueba y 5200101–5200148 en testigo | 96 | 960 |
| Deriva cromática | deriva | 5300001–5300048 | 48 | 192 |
| Luz y movimiento | estres | 5400001–5400096 | 96 | 768 |

En total son 240 manos sintéticas y 1.920 videos. Ver los [dos retos](../reto/README.md). Los perfiles ausentes permanecen en el denominador.

## Qué cambia en una misma mano

Cada mano principal aporta cuatro recuperaciones y seis controles. El análisis se limita a los primeros diez segundos desde la retirada.

| Índices | Escenas |
|---|---|
| 0 y 1 | Recuperación corta y detención correspondiente |
| 2 y 3 | Recuperación larga y detención correspondiente |
| 4 y 5 | Ausencia de blanqueamiento y recuperación aún activa sin cruce |
| 6 y 7 | Mismas recuperaciones que 0 y 2 con rebote después del cruce |
| 8 y 9 | Misma detención que 3 con brillo móvil o deriva local de color |

La duración corta varía de 1,25 a menos de 4 s. Para la larga se equilibran tres intervalos delimitados por 4, 6, 8 y 9,5 s. Cada combinación de cámara, brazo e intervalo largo contiene ocho manos en la confirmación. Esta distribución es experimental.

En el brazo testigo se fijan exposición y contraste en 1. El brazo de prueba reparte el contraste en tres niveles de 2, 3,25 y 4,5. Por cámara se asignan seis manos a cada exposición de 0,88, 1,16 y 1,48 y tres a cada una de 1,80 y 2,10. Las manos cambian entre brazos. Los efectos de la exposición y del contraste pueden confundirse con los de la composición de cada grupo.

## Reproducción

Se necesita el entorno de investigación, las dependencias históricas, los modelos de extracción y la biblioteca de piel local. Desde esta carpeta, definir P como ruta absoluta del intérprete correspondiente. En una copia de trabajo con los manifiestos históricos disponibles, ejecutar los siguientes comandos. El generador emplea diez procesos y admite reanudación por mano.

```sh
. ./entorno.sh
"$P" -B sets114.py
"$P" -B integridad114.py --diseño
"$P" -Bu banco114.py
"$P" -B integridad114.py
"$P" -B controles114.py -v
```

El archivo local `build/ciclos114/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu extraer114.py 119 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos114.py
"$P" -B perfiles114.py
"$P" -B ausencias114.py
"$P" -B ausencias114.py --repeat
"$P" -B integridadGlobal114.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. También verifica que cada fila compacta reproduce las 13 dianas de la observación original, el promedio de ocho puntos del halo y el de quince de falange, junto con su calidad de registro. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Perfiles](Perfiles.json) compara las observaciones completas sin procesar de 39 instantes por 150 puntos por 4 canales contra los bancos previos del 84 al 113 y entre los tres bancos nuevos. Solo se compara la matriz de observaciones. Las ausencias de perfil no se cuentan como duplicados. Las coincidencias dentro de una mano se informan aun si las huellas de los MP4 no coinciden.
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.


## Intervenciones y disponibilidad de seguimiento

En 119 se exigió que cada cambio de escena empezara después de un intervalo común. Las 576 parejas de la confirmación fueron distinguibles en imágenes al terminar y ninguna difirió antes del límite previsto. La auditoría más específica de brillo y deriva examinó 288 parejas de 119 y deriva.

| Intervención | Pares con perfiles en ambos videos | Ventanas completas antes del primer cambio | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención, 119 | 95/96 | 2.421 | 0 |
| Deriva en detención, 119 | 95/96 | 2.426 | 0 |
| Deriva en recuperación, reto | 47/48 | 1.215 | 0 |
| Deriva en detención, reto | 46/48 | 1.194 | 0 |

En las 283 parejas con ambos perfiles coincidieron el origen detectado, el color de reposo, el RGB y la calidad de seguimiento en las 7.256 ventanas completas previas al cambio. En cuatro de las cinco parejas restantes faltaron ambos perfiles. En la mano sintética 5300040 el perfil de detención faltó únicamente en la variante sin deriva. El primer fotograma distinto aparece a los 5,63 s de la retirada. La selección retrospectiva puede depender de los fotogramas tardíos aunque se conserve la señal inicial en las parejas que sí entran. Ignorar las ausencias al evaluar la robustez de la entrada ocultaría esa diferencia.

## Cobertura de la extracción, antes de puntuar tiempos

| Banco | Manos con guante | Perfiles disponibles | Manos con alguna ausencia | Tejido perdido | Retirada discordante |
|---|---:|---:|---:|---:|---:|
| 119 | 42 | 949 de 960 | 3 | 2 | 9 |
| Deriva | 22 | 187 de 192 | 2 | 1 | 4 |
| Estrés | 46 | 768 de 768 | 0 | 0 | 0 |
| **Total** | **110** | **1.904 de 1.920** | **5** | **3** | **13** |

Las matrices de observación de los 1.904 perfiles resultaron distintas entre sí y distintas de los 19.541 perfiles históricos comparados. Esta comprobación detecta la reutilización exacta de las observaciones crudas. Las muestras pueden compartir otros rasgos del generador.

# Bancos sintéticos de Capilar 126 a 130

El [protocolo](../Protocolo.md) reserva la confirmación y los dos retos para después de fijar el lector. Se estudian manos distintas de las anteriores con el [simulador 82](../../Invariancia82/simulador/README.md). Las semillas, claves y huellas SHA-256 se cotejan con los manifiestos anteriores, sin consultar la reserva 2.1.5. Aquí no se ajustan umbrales ni se comparan resultados de tiempos predichos. La unidad de remuestreo es la mano.

| Uso | Lote | Semillas | Manos | Videos |
|---|---|---|---:|---:|
| Confirmación | 131 | 5800001–5800048 en prueba y 5800101–5800148 en testigo | 96 | 960 |
| Deriva cromática | deriva | 5900001–5900048 | 48 | 192 |
| Luz y movimiento, de 6 a menos de 8 s | estres | 6000001–6000096 | 96 | 768 |

En total son 240 manos sintéticas y 1.920 videos. Ver los [dos retos](../reto/README.md). Los perfiles ausentes permanecen en el denominador. El reto de estrés concentra las 96 manos en [un intervalo específico](../reto/Intervalo.md). Se mantienen intactos los diseños del confirmatorio y la deriva.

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

Se necesita el entorno de investigación, las dependencias históricas, los modelos de extracción y la biblioteca de piel local. Desde esta carpeta, definir P como ruta absoluta del intérprete correspondiente. En una copia de trabajo con los manifiestos históricos disponibles, ejecutar los siguientes comandos. El generador emplea nueve procesos y admite reanudación por mano.

```sh
. ./entorno.sh
"$P" -B sets126.py
"$P" -B integridad126.py --diseño
"$P" -Bu banco126.py
"$P" -B integridad126.py
"$P" -B controles126.py -v
```

El archivo local `build/ciclos126/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu extraer126.py 131 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos126.py
"$P" -B perfiles126.py
"$P" -B ausencias126.py
"$P" -B ausencias126.py --repeat
"$P" -B integridadGlobal126.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. También verifica que cada fila compacta reproduce las 13 dianas de la observación original, el promedio de ocho puntos del halo y el de quince de falange, junto con su calidad de registro. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Perfiles](Perfiles.json) compara las observaciones completas sin procesar de 39 instantes por 150 puntos por 4 canales contra los bancos previos del 84 al 125 y entre los tres bancos nuevos. Solo se compara la matriz de observaciones. Las ausencias de perfil no se cuentan como duplicados. Las coincidencias dentro de una mano se informan aun si las huellas de los MP4 no coinciden.
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.

## Seguimiento antes del cambio óptico

Las 576 parejas de prefijo protegido del lote 131 se diferenciaron después de la codificación. Ninguna divergió antes de lo previsto. Dentro de ese lote y el banco de deriva se buscaron indicios de que los cambios tardíos de luz o color alteraran el seguimiento de cuadros anteriores.

| Intervención | Parejas con ambos perfiles | Ventanas completas anteriores al cambio | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención, 131 | 94/96 | 2.441 | 0 |
| Deriva en detención, 131 | 94/96 | 2.441 | 0 |
| Deriva en recuperación, reto | 47/48 | 1.217 | 0 |
| Deriva en detención, reto | 47/48 | 1.219 | 0 |

Las 282 parejas comparables coincidieron en origen temporal, reposo, RGB y calidad de seguimiento durante las 7.318 ventanas completas anteriores al cambio. Las otras seis parejas carecían de ambos perfiles.

## Disponibilidad de perfiles

| Banco | Manos con guante | Perfiles disponibles | Manos con ausencias | Ausencias por pérdida de tejido |
|---|---:|---:|---:|---:|
| 131 | 50 | 940 de 960 | 2 | 20 |
| Deriva | 30 | 188 de 192 | 1 | 4 |
| Estrés | 48 | 768 de 768 | 0 | 0 |
| **Total** | **128** | **1.896 de 1.920** | **3** | **24** |

La extracción obtuvo una entrada en el 98,75 % de los videos. Las 24 pérdidas se reprodujeron al repetir la extracción. Se concentraron en tres manos completas.

Las 240 semillas y los 1.920 archivos fueron distintos de las 6.666 semillas y 49.707 huellas SHA-256 históricas examinadas. Las 1.896 matrices de observaciones fueron únicas entre sí y diferentes de las 23.352 observaciones previas cotejadas. Los tres bancos incluyen [referencias de color](../reto/README.md#referencia-física).

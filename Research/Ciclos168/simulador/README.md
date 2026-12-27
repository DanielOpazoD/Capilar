# Bancos sintéticos de Capilar 168 a 172

El [protocolo](../Protocolo.md) reserva la confirmación y los dos retos para después de fijar el lector. Se estudian manos distintas de las anteriores con el [simulador 82](../../Invariancia82/simulador/README.md). La separación incluye la [réplica independiente 148R](../../Ciclos144/replica/README.md). Las semillas, claves y huellas SHA-256 se cotejan con los manifiestos anteriores, sin consultar la reserva 2.1.5. Aquí no se ajustan umbrales ni se comparan resultados de tiempos predichos. La unidad de remuestreo es la mano.

| Uso | Lote | Semillas | Manos | Videos |
|---|---|---|---:|---:|
| Confirmación | 173 | 8100001–8100048 en prueba y 8100101–8100148 en testigo | 96 | 960 |
| Deriva cromática | deriva | 8200001–8200048 | 48 | 192 |
| Luz y movimiento, de 6 a menos de 8 s | estres | 8300001–8300096 | 96 | 768 |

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

Se necesita el entorno de investigación, las dependencias históricas, los modelos de extracción y la biblioteca de piel local. Desde esta carpeta, definir P como ruta absoluta del intérprete correspondiente. En una copia de trabajo con los manifiestos históricos disponibles, ejecutar los siguientes comandos. El generador emplea siete procesos y admite reanudación por mano.

```sh
. ./entorno.sh
"$P" -B sets168.py
"$P" -B integridad168.py --diseño
"$P" -Bu banco168.py
"$P" -B integridad168.py
"$P" -B controles168.py -v
```

El archivo local `build/ciclos168/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu simulador/extraer168.py 173 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos168.py
"$P" -B perfiles168.py
"$P" -B ausencias168.py
"$P" -B ausencias168.py --repeat
"$P" -B integridadGlobal168.py
"$P" -B variantes168.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. También verifica que cada fila compacta reproduce las 13 dianas de la observación original, el promedio de ocho puntos del halo y el de quince de falange, junto con su calidad de registro. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Perfiles](Perfiles.json) compara las observaciones completas sin procesar de 39 instantes por 150 puntos por 4 canales contra los bancos previos del 84 al 167, incluida la réplica 148R y entre los tres bancos nuevos. Solo se compara la matriz de observaciones. Las ausencias de perfil no se cuentan como duplicados. Las coincidencias dentro de una mano se informan aun si las huellas de los MP4 no coinciden.
- [Variantes](Variantes.json) comprueba por separado que no se compartan semillas, claves ni huellas SHA-256 con las 50 películas del [estudio de compresión de la serie 126](../../Ciclos126/compresion/README.md), las seis de la [serie 144](../../Ciclos144/reto/Compresion.md), las 768 del [ensayo de la serie 150](../../Ciclos150/codec150.py), las 384 del [ensayo de la serie 156](../../Ciclos156/codec156.py), las 384 del [ensayo de la serie 162](../../Ciclos162/codec162.py) y las dos [exportaciones adicionales sin pérdidas de la mano 8000076](../../Ciclos162/reto/Colisiones.md).
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.

## Seguimiento antes del cambio óptico

| Intervención | Parejas con ambos perfiles | Ventanas completas anteriores al cambio | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención, 173 | 93/96 | 2.355 | 0 |
| Deriva en detención, 173 | 93/96 | 2.357 | 0 |
| Deriva en recuperación, reto | 46/48 | 1.201 | 0 |
| Deriva en detención, reto | 46/48 | 1.202 | 0 |

En las 278 parejas comparables coincidieron la retirada estimada, el reposo, el RGB y la calidad del seguimiento en las 7.115 ventanas completas anteriores a la divergencia de las imágenes.

## Disponibilidad de perfiles

| Banco | Manos con guante | Perfiles disponibles | Manos con ausencias | Causas de ausencia |
|---|---:|---:|---:|---|
| 173 | 47 | 930 de 960 | 4 | 9 por retirada discordante, 10 por reposo oculto, 11 por tejido perdido |
| Deriva | 30 | 184 de 192 | 2 | 4 por retirada discordante, 4 por tejido perdido |
| Estrés | 45 | 768 de 768 | 0 | Ninguna |

Se reprodujeron las causas de las 38 ausencias. La extracción proporcionó 1.882 entradas de 1.920 videos (98,02 %). La disponibilidad de entrada y la cobertura de mediciones son métricas distintas.

Las 240 semillas y las 1.920 huellas SHA-256 distintas de los 1.920 videos fueron ajenas a las 8.442 semillas y 63.910 huellas históricas cotejadas. Por separado, se descartó la coincidencia con las 1.006 recodificaciones adicionales de las series 126, 144, 150, 156 y 162. Las 1.882 matrices de observación válidas fueron distintas de los 37.438 perfiles históricos examinados. En esta serie se contabilizaron 1.882 matrices distintas.

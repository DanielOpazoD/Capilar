# Bancos sintéticos de Capilar 162 a 166

El [protocolo](../Protocolo.md) reserva la confirmación y los dos retos para después de fijar el lector. Se estudian manos distintas de las anteriores con el [simulador 82](../../Invariancia82/simulador/README.md). La separación incluye la [réplica independiente 148R](../../Ciclos144/replica/README.md). Las semillas, claves y huellas SHA-256 se cotejan con los manifiestos anteriores, sin consultar la reserva 2.1.5. Aquí no se ajustan umbrales ni se comparan resultados de tiempos predichos. La unidad de remuestreo es la mano.

| Uso | Lote | Semillas | Manos | Videos |
|---|---|---|---:|---:|
| Confirmación | 167 | 7800001–7800048 en prueba y 7800101–7800148 en testigo | 96 | 960 |
| Deriva cromática | deriva | 7900001–7900048 | 48 | 192 |
| Luz y movimiento, de 6 a menos de 8 s | estres | 8000001–8000096 | 96 | 768 |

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
"$P" -B sets162.py
"$P" -B integridad162.py --diseño
"$P" -Bu banco162.py
"$P" -B integridad162.py
"$P" -B controles162.py -v
```

El archivo local `build/ciclos162/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu simulador/extraer162.py 167 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos162.py
"$P" -B perfiles162.py
"$P" -B ausencias162.py
"$P" -B ausencias162.py --repeat
"$P" -B integridadGlobal162.py
"$P" -B variantes162.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. También verifica que cada fila compacta reproduce las 13 dianas de la observación original, el promedio de ocho puntos del halo y el de quince de falange, junto con su calidad de registro. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Perfiles](Perfiles.json) compara las observaciones completas sin procesar de 39 instantes por 150 puntos por 4 canales contra los bancos previos del 84 al 161, incluida la réplica 148R y entre los tres bancos nuevos. Solo se compara la matriz de observaciones. Las ausencias de perfil no se cuentan como duplicados. Las coincidencias dentro de una mano se informan aun si las huellas de los MP4 no coinciden.
- [Variantes](Variantes.json) comprueba por separado que no se compartan semillas, claves ni huellas SHA-256 con las 50 películas del [estudio de compresión de la serie 126](../../Ciclos126/compresion/README.md), las seis de la [serie 144](../../Ciclos144/reto/Compresion.md), las 768 del [ensayo de la serie 150](../../Ciclos150/codec150.py) y las 384 del [ensayo de la serie 156](../../Ciclos156/codec156.py).
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.

## Seguimiento antes del cambio óptico

| Intervención | Parejas con ambos perfiles | Ventanas completas anteriores al cambio | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención, 167 | 95/96 | 2.475 | 0 |
| Deriva en detención, 167 | 95/96 | 2.477 | 0 |
| Deriva en recuperación, reto | 48/48 | 1.245 | 0 |
| Deriva en detención, reto | 48/48 | 1.244 | 0 |

En las 286 parejas comparables coincidieron la retirada estimada, el reposo, el RGB y la calidad del seguimiento en las 7.441 ventanas completas anteriores a la divergencia de las imágenes.

## Disponibilidad de perfiles

| Banco | Manos con guante | Perfiles disponibles | Manos con ausencias | Causas de ausencia |
|---|---:|---:|---:|---|
| 167 | 39 | 949 de 960 | 2 | 11 por tejido perdido |
| Deriva | 28 | 192 de 192 | 0 | Ninguna |
| Estrés | 42 | 760 de 768 | 1 | 8 por retirada discordante |

Se reprodujeron las causas de las 19 ausencias. La extracción proporcionó 1.901 entradas de 1.920 videos (99,01 %). La disponibilidad de entrada y la cobertura de mediciones son métricas distintas.

Las 240 semillas y las 1.919 huellas SHA-256 distintas de los 1.920 videos fueron ajenas a las 8.202 semillas y 61.991 huellas históricas cotejadas. Por separado, se descartó la coincidencia con las 812 recodificaciones adicionales de las series 126, 144, 150 y 156. Las 1.901 matrices de observación válidas fueron distintas de los 35.537 perfiles históricos examinados. En esta serie se contabilizaron 1.900 matrices distintas.

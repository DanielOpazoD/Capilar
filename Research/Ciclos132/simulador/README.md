# Bancos sintéticos de Capilar 132 a 136

El [protocolo](../Protocolo.md) reserva la confirmación y los dos retos para después de fijar el lector. Se estudian manos distintas de las anteriores con el [simulador 82](../../Invariancia82/simulador/README.md). Las semillas, claves y huellas SHA-256 se cotejan con los manifiestos anteriores, sin consultar la reserva 2.1.5. Aquí no se ajustan umbrales ni se comparan resultados de tiempos predichos. La unidad de remuestreo es la mano.

| Uso | Lote | Semillas | Manos | Videos |
|---|---|---|---:|---:|
| Confirmación | 137 | 6100001–6100048 en prueba y 6100101–6100148 en testigo | 96 | 960 |
| Deriva cromática | deriva | 6200001–6200048 | 48 | 192 |
| Luz y movimiento, de 6 a menos de 8 s | estres | 6300001–6300096 | 96 | 768 |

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
"$P" -B sets132.py
"$P" -B integridad132.py --diseño
"$P" -Bu banco132.py
"$P" -B integridad132.py
"$P" -B controles132.py -v
```

El archivo local `build/ciclos132/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu extraer132.py 137 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos132.py
"$P" -B perfiles132.py
"$P" -B ausencias132.py
"$P" -B ausencias132.py --repeat
"$P" -B integridadGlobal132.py
"$P" -B variantes132.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. También verifica que cada fila compacta reproduce las 13 dianas de la observación original, el promedio de ocho puntos del halo y el de quince de falange, junto con su calidad de registro. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Perfiles](Perfiles.json) compara las observaciones completas sin procesar de 39 instantes por 150 puntos por 4 canales contra los bancos previos del 84 al 131 y entre los tres bancos nuevos. Solo se compara la matriz de observaciones. Las ausencias de perfil no se cuentan como duplicados. Las coincidencias dentro de una mano se informan aun si las huellas de los MP4 no coinciden.
- [Variantes](Variantes.json) comprueba por separado que no se compartan semillas, claves ni huellas SHA-256 con las 50 películas del [estudio de compresión anterior](../../Ciclos126/compresion/README.md), que reutilizaban cinco manos del reto de estrés.
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.

## Seguimiento antes del cambio óptico

| Intervención | Parejas con ambos perfiles | Ventanas completas anteriores al cambio | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención, 137 | 95/96 | 2.496 | 0 |
| Deriva en detención, 137 | 95/96 | 2.498 | 0 |
| Deriva en recuperación, reto | 47/48 | 1.194 | 0 |
| Deriva en detención, reto | 47/48 | 1.195 | 0 |

En las 284 parejas comparables coincidieron la retirada estimada, el reposo, el RGB y la calidad del seguimiento en las 7.383 ventanas completas anteriores a la divergencia de las imágenes.

## Disponibilidad de perfiles

| Banco | Manos con guante | Perfiles disponibles | Manos con ausencias | Causas de ausencia |
|---|---:|---:|---:|---|
| 137 | 46 | 950 de 960 | 2 | 1 por tejido perdido, 9 por retirada discordante |
| Deriva | 24 | 188 de 192 | 1 | 4 por tejido perdido |
| Estrés | 47 | 768 de 768 | 0 | Ninguna |

Se reprodujeron las causas de las 14 ausencias. La extracción proporcionó 1.906 entradas de 1.920 videos (99,27 %). La disponibilidad de entrada y la cobertura de mediciones son métricas distintas.

Las 240 semillas y las 1.918 huellas SHA-256 distintas de los 1.920 videos fueron ajenas a las 6.906 semillas y 51.627 huellas históricas cotejadas. Por separado, se descartó la coincidencia con las 40 recodificaciones adicionales de la serie 126. Las 1.906 matrices de observación válidas fueron distintas de los 25.248 perfiles históricos examinados. Dentro del nuevo reto de estrés hay [dos parejas idénticas con desenlaces distintos](../reto/Colisiones.md), por lo que quedaron 1.904 matrices únicas.

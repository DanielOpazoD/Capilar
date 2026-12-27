# Bancos sintéticos de Capilar 120 a 124

El [protocolo](../Protocolo.md) reserva la confirmación y los dos retos para después de fijar el lector. Se estudian manos distintas de las anteriores con el [simulador 82](../../Invariancia82/simulador/README.md). Las semillas, claves y huellas SHA-256 se cotejan con los manifiestos anteriores, sin consultar la reserva 2.1.5. Aquí no se ajustan umbrales ni se comparan resultados de tiempos predichos. La unidad de remuestreo es la mano.

| Uso | Lote | Semillas | Manos | Videos |
|---|---|---|---:|---:|
| Confirmación | 125 | 5500001–5500048 en prueba y 5500101–5500148 en testigo | 96 | 960 |
| Deriva cromática | deriva | 5600001–5600048 | 48 | 192 |
| Luz y movimiento | estres | 5700001–5700096 | 96 | 768 |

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

Se necesita el entorno de investigación, las dependencias históricas, los modelos de extracción y la biblioteca de piel local. Desde esta carpeta, definir P como ruta absoluta del intérprete correspondiente. En una copia de trabajo con los manifiestos históricos disponibles, ejecutar los siguientes comandos. El generador emplea nueve procesos y admite reanudación por mano.

```sh
. ./entorno.sh
"$P" -B sets120.py
"$P" -B integridad120.py --diseño
"$P" -Bu banco120.py
"$P" -B integridad120.py
"$P" -B controles120.py -v
```

El archivo local `build/ciclos120/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu extraer120.py 125 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos120.py
"$P" -B perfiles120.py
"$P" -B ausencias120.py
"$P" -B ausencias120.py --repeat
"$P" -B integridadGlobal120.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. También verifica que cada fila compacta reproduce las 13 dianas de la observación original, el promedio de ocho puntos del halo y el de quince de falange, junto con su calidad de registro. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Perfiles](Perfiles.json) compara las observaciones completas sin procesar de 39 instantes por 150 puntos por 4 canales contra los bancos previos del 84 al 119 y entre los tres bancos nuevos. Solo se compara la matriz de observaciones. Las ausencias de perfil no se cuentan como duplicados. Las coincidencias dentro de una mano se informan aun si las huellas de los MP4 no coinciden.
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.

## Seguimiento antes del cambio óptico

El lote principal contiene 576 parejas con prefijo protegido. En todas apareció una diferencia decodificada y ninguna divergió antes de lo previsto. La siguiente tabla examina un subconjunto del principal y las intervenciones de deriva con especial atención a posibles efectos de los fotogramas posteriores en el seguimiento.

| Intervención | Pares con ambos perfiles | Ventanas completas antes del cambio | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención, 125 | 95/96 | 2.468 | 0 |
| Deriva en detención, 125 | 95/96 | 2.466 | 0 |
| Deriva en recuperación, reto | 48/48 | 1.245 | 0 |
| Deriva en detención, reto | 48/48 | 1.243 | 0 |

En las 286 parejas comparables coincidieron el instante de retirada estimado, el color de reposo, el RGB y la calidad del seguimiento en las 7.422 ventanas completas previas al cambio. En las dos parejas restantes faltaron ambos perfiles. Las observaciones de estas intervenciones están agrupadas por mano.

## Disponibilidad de perfiles

| Banco | Manos con guante | Perfiles disponibles | Manos con ausencias | Tejido perdido | Retirada discordante |
|---|---:|---:|---:|---:|---:|
| 125 | 41 | 955 de 960 | 1 | 5 | 0 |
| Deriva | 25 | 192 de 192 | 0 | 0 | 0 |
| Estrés | 46 | 760 de 768 | 2 | 4 | 4 |
| **Total** | **112** | **1.907 de 1.920** | **3** | **9** | **4** |

El seguimiento proporcionó una entrada en el 99,32 % de los videos. Se reprodujeron las causas de las 13 ausencias. La concentración en tres manos recuerda que varias tomas de una mano pueden fallar juntas.

Los 1.920 archivos tienen huellas SHA-256 distintas entre sí y de las 47.787 huellas históricas cotejadas. Las 240 semillas son distintas de las 6.426 previas. Las 1.907 matrices de observación también son distintas entre sí y de las 21.445 observaciones anteriores examinadas. Los tres bancos disponen de [referencias de color y una auditoría de resolución temporal](../reto/README.md#cuánto-cambia-el-cruce-por-muestrear-la-curva).

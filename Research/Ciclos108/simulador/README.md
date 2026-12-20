# Bancos sintéticos de Capilar 108 a 113

El [protocolo](../Protocolo.md) reserva 108 para analizar escenas anteriores y 112 para un contraste externo. Los bancos nuevos miden la transferencia a otras semillas del [simulador 82](../../Invariancia82/simulador/README.md). La unidad de comparación y de remuestreo es la mano. Los videos de una misma mano comparten tejido, cámara y operador.

| Uso | Lote | Semillas de prueba | Semillas de testigo | Manos | Videos |
|---|---:|---|---|---:|---:|
| Desarrollo | 109 | 4900001–4900024 | 4900101–4900124 | 48 | 480 |
| Desarrollo | 110 | 4901001–4901024 | 4901101–4901124 | 48 | 480 |
| Desarrollo | 111 | 4902001–4902024 | 4902101–4902124 | 48 | 480 |
| Confirmación | 113 | 4904001–4904048 | 4904101–4904148 | 96 | 960 |

Se añaden [dos retos](../reto/README.md) con otras 144 manos. El conjunto suma 384 manos y 3.360 videos. La confirmación y los retos se puntúan tras fijar el modelo. Los perfiles ausentes permanecen en el denominador.

## Qué cambia en una misma mano

Cada mano principal aporta cuatro recuperaciones y seis controles. El análisis se limita a los primeros diez segundos desde la retirada.

| Índices | Escenas |
|---|---|
| 0 y 1 | Recuperación corta y detención correspondiente |
| 2 y 3 | Recuperación larga y detención correspondiente |
| 4 y 5 | Ausencia de blanqueamiento y recuperación aún activa sin cruce |
| 6 y 7 | Mismas recuperaciones que 0 y 2 con rebote después del cruce |
| 8 y 9 | Misma detención que 3 con brillo móvil o deriva local de color |

La duración corta varía de 1,25 a menos de 4 s. Para la larga se equilibran tres intervalos delimitados por 4, 6, 8 y 9,5 s. Cada combinación de cámara, brazo e intervalo largo contiene cuatro manos en cada lote de desarrollo y ocho en la confirmación. Esta distribución es experimental.

En el brazo testigo se fijan exposición y contraste en 1. El brazo de prueba reparte el contraste en tres niveles de 2, 3,25 y 4,5. Por cámara se asignan tres manos a cada exposición de 0,88, 1,16, 1,48 y 1,80 en cada lote de desarrollo. En la confirmación se asignan seis manos por cámara a cada una de las primeras tres exposiciones y tres a cada una de 1,80 y 2,10. Las manos cambian entre brazos. Los efectos de la exposición y del contraste pueden confundirse con los de la composición de cada grupo.

## Reproducción

Se necesita el entorno de investigación, las dependencias históricas, los modelos de extracción y la biblioteca de piel local. Desde esta carpeta, definir P como ruta absoluta del intérprete correspondiente. En una copia de trabajo con los manifiestos históricos disponibles, ejecutar los siguientes comandos. El generador emplea nueve procesos y admite reanudación por mano.

```sh
. ./entorno.sh
"$P" -B sets108.py
"$P" -B integridad108.py --diseño
"$P" -Bu banco108.py
"$P" -B integridad108.py
"$P" -B controles108.py -v
```

El archivo local `build/ciclos108/sets.json` fija las semillas antes de generar las películas. El sello `ready.json` se refiere a los manifiestos y al déficit de referencia. La extracción compacta y la referencia de color se publican por separado. Generar ambos retos y el color según [sus instrucciones](../reto/README.md) antes de ejecutar el resto.

```sh
cd ..
. ./entorno.sh
"$P" -Bu extraer108.py 109 110 111 113 estres deriva
cd simulador
. ./entorno.sh
"$P" -B prefijos108.py
"$P" -B ausencias108.py
"$P" -B ausencias108.py --repeat
"$P" -B integridadGlobal108.py
```

## Qué verifica cada auditoría

- [Integridad](Integridad.json) contrasta las películas y los identificadores del banco principal con las huellas históricas disponibles. Revisa las parejas durante su prefijo protegido.
- [Integridad conjunta](IntegridadGlobal.json) incorpora los dos retos. Comprueba la separación por semilla, clave y SHA-256, la presencia de perfiles y la alineación del déficit entre archivos. Las familias de generadores y las bibliotecas de apariencia pueden compartir componentes aunque todas las semillas sean distintas.
- [Prefijos](Prefijos.json) compara en cada gemelo óptico las ventanas RGB completas anteriores a la primera diferencia decodificada. Una diferencia temprana con idéntico prefijo señala dependencia de fotogramas posteriores en el extractor retrospectivo. Una coincidencia en esta prueba tampoco certifica uso en tiempo real.
- [Ausencias](Ausencias.json) repite la segmentación y el seguimiento de cada toma sin perfil. Una segunda ejecución exige reproducir la causa y sus datos de visibilidad. La disponibilidad de un perfil es una condición de entrada y no equivale a emitir una cifra de T90.

Todos los resultados de estas auditorías describen el banco y la extracción. La comparación de lectores se realiza aparte.

## Controles del banco generado

En las 240 manos de los cuatro lotes se revisaron 1.440 parejas. Las 1.440 mostraron alguna diferencia de imagen después del prefijo protegido. Ninguna se separó antes de lo programado.

Para aislar el efecto del artefacto local se consideraron 576 pares de los cuatro lotes y de deriva. En ocho faltó al menos un perfil. En los 568 restantes los dos inicios coincidieron, al igual que el color de reposo y las 14.667 ventanas previas a la primera diferencia de imagen, tanto en RGB como en calidad de seguimiento.

| Intervención y estado | Pares con perfiles | Ventanas previas completas | Ventanas RGB distintas |
|---|---:|---:|---:|
| Brillo en detención | 237 de 240 | 6.120 | 0 |
| Deriva en detención | 284 de 288 | 7.337 | 0 |
| Deriva en recuperación | 47 de 48 | 1.210 | 0 |

El análisis de prefijos se refiere al brillo y a la deriva locales. El factorial de foco y movimiento tiene controles de imagen y geometría separados.

## Disponibilidad tras repetir la extracción fallida

| Banco | Manos con guante | Perfiles disponibles | Manos con alguna ausencia | Tejido perdido | Retirada discordante |
|---|---:|---:|---:|---:|---:|
| 109 | 23 | 480 de 480 | 0 | 0 | 0 |
| 110 | 26 | 472 de 480 | 3 | 6 | 2 |
| 111 | 24 | 479 de 480 | 1 | 1 | 0 |
| 113 | 46 | 940 de 960 | 2 | 20 | 0 |
| Deriva | 24 | 188 de 192 | 1 | 0 | 4 |
| Estrés | 44 | 760 de 768 | 1 | 0 | 8 |
| **Total** | **187** | **3.319 de 3.360** | **8** | **27** | **14** |

La segunda ejecución reprodujo las 41 ausencias. En la confirmación, las veinte corresponden a dos manos completas. Contarlas como veinte fallos independientes exageraría la precisión estadística.

La auditoría conjunta separó 384 semillas, 3.360 claves y 3.359 SHA-256 de las 5.802 semillas, 42.509 claves y 42.508 SHA-256 históricos disponibles. Un [par del mismo tejido](../reto/README.md#cuando-el-mismo-mp4-admite-dos-desenlaces) comparte contenido y conserva ambas etiquetas. Se exige que cada repetición esté justificada por una pareja verificada de una misma mano e intervención. No se admite compartir contenido entre manos ni entre lotes.

## Contraste posterior de compresión

En la mano 5000007 reutilizamos los dos flujos RGB originales de 462 fotogramas de 144 × 256. Las variantes conservaron el mismo renderizado. Solo cambiamos la codificación. Esta prueba se realizó tras detectar el gemelo y quedó fuera de la selección del modelo. Los MP4 originales siguen intactos.

| Entrada o codificación | Fotogramas con diferencias | Píxeles distintos acumulados | Posiciones distintas | Diferencia máxima por canal |
|---|---:|---:|---:|---:|
| RGB antes de codificar | 21 | 4.797 | 1.468 | 1 |
| YUV420p, CRF 18 | 19 | 9.141 | 2.048 | 11 |
| YUV420p, CRF 23 | 10 | 3.121 | 392 | 3 |
| YUV420p, CRF 27 original | 0 | 0 | 0 | 0 |
| YUV420p, CRF 32 | 0 | 0 | 0 | 0 |
| YUV420p, CRF 0 | 20 | 3.490 | 1.419 | 4 |
| RGB sin pérdidas, CRF 0 | 21 | 4.797 | 1.468 | 1 |

Se decodificó cada variante a RGB24. Un píxel cuenta si difiere al menos un canal entre los dos desenlaces. El acumulado suma los recuentos por fotograma. La columna de posiciones cuenta cada coordenada espacial una sola vez en toda la toma.

El control RGB sin pérdidas reprodujo exactamente cada entrada. El control YUV420p a CRF 0 preserva lo que llega al codificador después de la conversión. La comparación en RGB muestra que la conversión de ida y vuelta ya altera la señal. En este par, la codificación original a CRF 27 volvió idénticas ambas películas, con el mismo SHA-256 de la captura previa. Con CRF 18 cambian más píxeles que en la entrada y aumenta la diferencia máxima, de modo que contar diferencias no basta para demostrar fidelidad al cambio del tejido. Una sola pareja seleccionada por este fallo no permite recomendar una configuración general.

El [informe](Compresion.json) incluye los comandos base, las huellas de los dos flujos y las de cada recodificación. Para repetir de forma aislada, ejecutar desde esta carpeta con la misma ruta P.

```sh
cd ../reto
. ./entorno.sh
"$P" -B compresion108.py
```

# Capilar 270–274 · ¿Qué sucede cuando los métodos se equivocan juntos?

**Se conserva Capilar 244 como referencia de investigación.** En 672 recuperaciones lentas simuladas, 274 entregó ocho cifras válidas más y sumó cuatro aciertos. La precisión entre las cifras emitidas bajó del 93,3 % al 90,8 %. Aparecieron dos falsos positivos adicionales frente a 244, uno en el examen nuevo y otro en el archivo. El candidato no cumple el criterio de sustitución. El reloj del iPhone sigue sin cambios.

[Abrir el panel](Panel.html) · [Mediciones](Tomas.csv) · [Admisiones adicionales](Adicionales.csv) · [Protocolo previo](Protocolo.md) · [Auditoría](Reproducir.md)

## Qué se midió

Se estimó el T90 programado del pulpejo desde el comienzo de la retirada. Una sola decisión a los 9,9 s de la retirada estimada. Si el tiempo aceptado alcanza 8 s se comunica ≥8 s. La auditoría conserva las estimaciones internas. Una abstención no califica la recuperación como prolongada.

El banco principal contiene 1.920 MP4 de 240 manos, con 864 recuperaciones y 1.056 controles. Otras 48 manos aportan 384 MP4 de confirmación. Se obtuvieron perfiles para 1.887 y 376 tomas respectivamente. Se mantuvieron todas las tomas al calcular cobertura. Hay datos sintéticos en los dos bancos. Las manos de confirmación son nuevas, pero proceden de la misma familia de simuladores. La reserva 2.1.5 quedó fuera.

## Recuperaciones de 6 a menos de 8 segundos

| Banco | Lector | Cifras válidas | Cobertura | Aciertos | Precisión | Error medio absoluto | Errores ≥1 s | FP del banco |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Examen | 244 | 93/480 | 19,4 % | 86 | 92,5 % | 0,231 s | 2 | 0 |
| Examen | 274 | 99/480 | 20,6 % | 88 | 88,9 % | 0,249 s | 1 | 1 |
| Confirmación | 244 | 41/192 | 21,4 % | 39 | 95,1 % | 0,146 s | 1 | 0 |
| Confirmación | 274 | 43/192 | 22,4 % | 41 | 95,3 % | 0,139 s | 1 | 0 |
| Ambos | 244 | 134/672 | 19,9 % | 125 | 93,3 % | 0,205 s | 3 | 0 |
| Ambos | 274 | 142/672 | 21,1 % | 129 | 90,8 % | 0,215 s | 2 | 1 |

Un acierto exige error absoluto estrictamente menor de medio segundo. La precisión divide los aciertos por las cifras válidas. La cobertura divide las cifras válidas por todas las recuperaciones. FP cuenta cada decisión de cruce en un control o antes de que haya ocurrido el cruce programado. Los controles de ambos bancos suman 1.248. La última columna se calcula sobre el banco completo. La suma de los dos bancos es descriptiva. Cada banco debía cumplir los criterios por separado.

**El cambio de reloj y las nuevas admisiones tuvieron efectos distintos.** De seis cifras añadidas en el examen principal, tres acertaron y tres erraron por 0,51 a 0,88 s. El cambio de reloj en las cifras previas perdió un acierto. Las dos cifras añadidas en la confirmación fueron aciertos. En 30.000 reponderaciones bayesianas por mano y familia, el intervalo central del 95 % del cambio de precisión en el examen fue de −8,03 a −0,80 puntos porcentuales y en confirmación de +0,01 a +1,06. Los intervalos describen variación entre las manos observadas. No incluyen sesgos del simulador ni validan el uso clínico.

Para todas las duraciones del examen principal, 244 acertó 181 de sus 200 cifras y 274 acertó 183 de 206. La cobertura pasó de 23,1 % a 23,8 %. En las 124 recuperaciones inferiores a 3 s ambos dieron 52 cifras y acertaron 51. En el archivo de 27.072 tomas hubo 2.886 cifras válidas y cinco FP con 244 frente a 2.923 y seis FP con 274. Los cinco errores de referencia se conservaron. El candidato corrigió una de las dos regresiones de 268 en el archivo y agregó un fallo distinto en el examen.

## Los dos errores que impiden el cambio

* [Pareja 303](Error275.md). El cruce ocurre a 7,974 s y el control se detiene en 89,9886 %. Con movimiento se les asignan 7,10 y 7,02 s. Sin esa intervención se rechazan los dos. La primera diferencia de imagen llega a 8,07 s.
* [Archivo 215](Error215.md). Tras detenerse en 89,42 %, la señal compartida engaña al reloj y al modelo de color. Se compararon cinco niveles de compresión sobre los mismos píxeles originales. El falso positivo aparece con CRF 27. Una sola mano no establece una configuración de cámara óptima.

## Qué cambió en los cinco ciclos

1. [270 · Error común](nube/README.md). Ocho redes en cuatro GPU NVIDIA L4 de Google Cloud, con 5.709 perfiles de entrenamiento, 1.915 de selección y 25.600 pasos. Se predicen el déficit de color, la incertidumbre y tres riesgos de equivocación compartida. En selección las cuatro familias coincidieron dentro de 0,5 s en 714 cruces. En 256 de ellos las cuatro erraron más de 0,5 s hacia el mismo lado. La estimación de gasto incluyendo espera es USD 0,47 y el acumulado estimado desde el ciclo 77 es USD 29,09 de USD 100. Se verificó la retirada de recursos temporales. El coste final depende de facturación.
2. [271 · Cámara](captura/README.md). Se añadió al laboratorio iOS la comparación entre señal directa y H.264, con análisis del núcleo de la zona de interés y de la correspondencia espacial. En la simulación de movimiento de 20 px, la discrepancia por compresión fue 0,006 y el error compartido 0,091. El núcleo redujo el error de nivel de 0,082 a 0,024 en ese escenario. La aplicación se compiló para iOS sin firma. El iPhone estaba desconectado. Falta una grabación en el dispositivo con referencia independiente.
3. [272 · Geometría](tejido/README.md). En 9.432 cuadros visibles con giro simulado, la proyección curva ubicó correctamente el centro en 4.494, frente a 808 con el plano y 3.055 con el rastreador 267. Al dar prioridad a 267 y usar la superficie curva ante pérdidas se alcanzaron 5.368. El centro inicial, diámetro y eje se proporcionaron al rastreador.
4. [273 · Identidad](tejido/Resultados.json). La superficie curva recuperó el punto en 96/96 reapariciones sin enlazar un sustituto en 4.368 cuadros de ausencia. La recuperación tardó una mediana de 0,67 s con giro y 0,25 s con deformación. En 18 clips dorsales se aceptaron 960/1.080 cuadros y en una toma privada corta, 8/36. No se conoce la posición verdadera en esos videos. La captura y la geometría se verificaron por separado y aún no alimentan al lector de T90.
5. [274 · Observabilidad](Regla274.json). Se compararon 286 pares de curvas aprendidas de recuperación y detención usando covarianza temporal, variaciones de referencia y los seis cierres finales. La admisión adicional exige que la hipótesis de cruce se mantenga frente a una deriva de dos puntos porcentuales, sobrepase verificaciones ópticas y tenga apoyo neuronal al descontar riesgos comunes. La regla conserva las admisiones de 244. En el tramo tardío utiliza el reloj regional previo para ellas y la mediana de cinco estimaciones para las nuevas. El ajuste temporal dejó fuera cada campaña de desarrollo por turno. La selección entre seis políticas en esas mismas campañas es exploratoria. [Desarrollo](Desarrollo274.json) y [sello](Sello.json).

## Lo que aprendimos sobre la señal

En el examen lento, el primer motivo de abstención fue la falta de respaldo de los lectores anteriores en 267 de las 381 recuperaciones rechazadas. En solo ocho faltaba el perfil. La pérdida de cobertura no se explica principalmente por fallos de seguimiento. La regla consulta los filtros en serie y en una misma película pueden coexistir varios motivos.

En 273 de las 448 parejas lentas con el inicio correctamente alineado en las dos tomas, la diferencia mediana programada en los últimos 1,5 s fue de 8,40 puntos porcentuales. La mediana anterior conservó 6,05, la nueva reconstrucción óptica 3,41 y la red 4,54. El número de parejas en que las dos estimaciones erraron más de dos puntos en la misma dirección bajó de 109 a 42 y 26 respectivamente. La reconstrucción reduce ese sesgo frecuente y a la vez aproxima las dos trayectorias. En 128 parejas equivalentes de confirmación, las diferencias medianas fueron 8,81, 6,03, 3,41 y 4,16. Este análisis se limita al subconjunto alineado. [Comparación por método](Separacion.json).

En 48 de las 672 parejas del examen todavía coincidían todos los píxeles al T90. La codificación explicaba 26 de los empates. En los otros 22 aún no había una diferencia en la entrada RGB. En el subgrupo de 28 manos próximas al umbral con todos los perfiles disponibles, a medio segundo del cruce, la luz explicó el 54,7 % de la variación intramano del contraste estudiado. El movimiento y sus interacciones explicaron el 41,5 %. El efecto aislado del cruce explicó el 2,5 %. Estos porcentajes dependen de las intervenciones programadas. [Análisis por etapa y confirmación](banco/Visibilidad.md).

**Prioridad de la próxima ronda.** Probar un reloj que localice el cruce solo cuando se conserve el contraste entre trayectorias rivales, además de minimizar el error absoluto del color. Penalizar en el entrenamiento que los perfiles de dos desenlaces distintos colapsen hacia el mismo promedio. Comparar en manos nuevas y con captura directa y referencia externa. Capilar 256 merece entrar como comparador específico. En los 672 lentos nuevos obtuvo los mismos 129 aciertos de 274 con cinco cifras menos, sin falsos positivos nuevos. El error medio en el examen principal subió frente a 244 y no se seleccionó otro candidato tras abrir los resultados.

Las 60 relecturas desde el MP4, incluidas las discrepancias de admisión, reprodujeron las decisiones con diferencia de tiempo máxima inferior a 0,33 ms. Esta es una comprobación de implementación y no representa el error del instrumento. Se auditaron 864 parejas. [Resultados completos](Resultado.json) · [Contrastes](Contrastes.json) · [Revisión con Claude y Gemini](Colaboracion.md).

Uso exclusivo de investigación. La precisión y los falsos positivos en estos experimentos no permiten determinar el rendimiento clínico ni la superioridad frente a observadores humanos.

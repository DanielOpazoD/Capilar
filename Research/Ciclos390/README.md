# Capilar 390–394 · Dónde se pierde el final del relleno

[Abrir laboratorio](Capilar394.html) · [Comparar los cuadros](Limite394.html) · [Protocolo](Plan.md) · [Decisión antes del examen](Decision394.md) · [Reproducción](Reproducir.md)

**La mejora del reloj se reproduce en las dos series entre 6 y menos de 8 segundos.** Frente a 376, el candidato suma 19 aciertos y ocho cifras netas. Las falsas alarmas bajan de 15 a 7, sin añadir ninguna frente a 376, 382 o 388. En la comparación más exigente apareció una alarma en un archivo donde 334R se había abstenido. Además, 394 no reconoció correctamente ninguna de las 128 recuperaciones de al menos 8 segundos. La decisión prefijada impide promover el modelo. Se conserva 376 como referencia experimental y se guardan los pesos y el lector de 394 para continuar las pruebas. La aplicación y la reserva 2.1.5 permanecieron intactas.

Son 960 observaciones nuevas sobre **24 manos simuladas**. Cada mano aporta 40 variantes correlacionadas. La simulación fuerza los fallos de interés. Los resultados no proporcionan tasas clínicas, no establecen pronóstico y no prueban superioridad frente a un observador humano.

## Resultado primario

| Medida | 376 | 382 | 388 | 394 |
|---|---:|---:|---:|---:|
| Cifras en 256 recuperaciones de 6 a menos de 8 s | 51 | 57 | 52 | 59 |
| Cobertura puntual | 19,9 % | 22,3 % | 20,3 % | 23,0 % |
| Error absoluto medio de esas cifras | 0,494 s | 0,450 s | 0,375 s | 0,347 s |
| Aciertos con error <0,5 s y categoría correcta | 31 | 40 | 39 | 50 |
| Aciertos entre las cifras | 60,8 % | 70,2 % | 75,0 % | 84,7 % |
| Aciertos entre los 256 intentos | 12,1 % | 15,6 % | 15,2 % | 19,5 % |
| Alarmas entre 576 controles sin cruce | 15 | 14 | 15 | 7 |
| Confirmación anterior al cruce real en 384 recuperaciones | 0 | 0 | 0 | 0 |
| Clasificación correcta como ≥8 s, de 128 | 0 | 0 | 2 | 0 |
| Clasificación errónea como <8 s, de 128 | 19 | 19 | 18 | 12 |

El 84,7 % corresponde solo a los 59 intentos con cifra en la franja objetivo. De las 256 recuperaciones, en 197 no se ofreció una cifra y en nueve se ofreció una fuera de tolerancia. Contando las 384 recuperaciones del banco completo, 394 emitió 71 cifras, con 50 aciertos, 0,444 s de error medio y 313 abstenciones. El criterio es estricto a los 0,5 s y el tiempo se cuenta desde el comienzo de la retirada. La confirmación es retrospectiva, por lo que un valor puede subestimar el T90 aun cuando el resultado se calculó después del cruce.

| Serie de 128 intentos en la franja objetivo | Cifras 376 → 394 | Aciertos | Error medio | Alarmas en sus 288 controles |
|---|---:|---:|---:|---:|
| Primera | 32 → 35 | 18 → 29 | 0,449 → 0,294 s | 9 → 3 |
| Réplica | 19 → 24 | 13 → 21 | 0,570 → 0,424 s | 6 → 4 |

### Cuánto aporta la estimación en los mismos videos

En los **49 casos compartidos** con 376, la media de error bajó de 0,514 a 0,360 s y los aciertos subieron de 29 a 41. El desfase medio del origen fue 0,014 s. En estos casos se redujeron tanto los adelantos de medio segundo o más como los retrasos, de diez a cuatro en cada dirección. De diez cifras añadidas acertaron nueve. Se retiraron dos cifras que eran correctas. Respecto de 388, en las 52 cifras compartidas el error bajó de 0,375 a 0,364 s. La ventaja es mucho menor ante ese comparador.

Con 10.000 remuestreos estratificados por mano, los intervalos descriptivos del 95 % del cambio frente a 376 fueron de −2 a +19 cifras, de +4 a +36 aciertos, de −0,253 a −0,046 s de error medio y de −0,227 a −0,069 s en cifras compartidas. Ocho de las 16 manos en la franja objetivo ganaron aciertos y dos perdieron. La ganancia de cobertura sigue siendo incierta y la diversidad de manos es reducida.

## Dónde falla

- **Controles.** Las siete alarmas proceden de detenciones entre el 89 y el 89,9 %. Ninguna de las 192 escenas sin evento recibió una respuesta. Cinco alarmas ocurrieron con compresión fuerte y cuatro con luz descendente. La alarma adicional frente a 334R ocurrió en la mano 30501003, con doble velocidad, detención al 89,5 %, luz estable y compresión fuerte. 376 y 388 ya la cometían.
- **Desde 8 s.** Hubo 116 abstenciones y 12 subestimaciones. Una subestimación es nueva frente a 334R y 364, en la mano 30501011, con cinética doble y luz descendente. Las dos clasificaciones prolongadas correctas de 388 se perdieron al exigir confirmación de 376. Ambas procedían de la mano 30502012. La política restringió de antemano la capacidad de recuperar estas clasificaciones. El silencio del sistema no significa que el relleno esté prolongado.
- **Abstenciones de 6 a menos de 8 s.** De las 197, 123 se explican por los filtros del tejido, 54 por posible detención, 16 por el reloj fuera del intervalo para rescatar el caso, dos por discrepancia y dos por seguimiento ausente. En 66 de esas 123 el único impedimento de la etapa de tejido fue la variable de calidad. Hay 138 controles que también fallan solo ese filtro en esa etapa. Quitar la exigencia sin otra evidencia podría admitir controles. [Desglose de filtros](Rechazo394.json).
- **Resultados al cambiar un factor.** Cada nivel de las filas siguientes incluye 128 recuperaciones de la franja prioritaria. El cambio de cinética compara los mismos tiempos, manos y condiciones. El guante es una característica entre manos y no se interpreta causalmente.

| Intervención | Cifras de 394 | Aciertos | Error entre cifras |
|---|---:|---:|---:|
| Hill → doble velocidad | 38 → 21 | 33 → 17 | 0,251 → 0,521 s |
| Compresión menor → mayor | 37 → 22 | 32 → 18 | 0,262 → 0,489 s |
| Sin desplazamiento añadido → con desplazamiento | 34 → 25 | 31 → 19 | 0,253 → 0,475 s |
| Luz estable → descendente | 28 → 31 | 25 → 25 | 0,284 → 0,403 s |

Las medias de esta tabla corresponden a selecciones distintas. [Contrastes por mano](Contrastes390.json) incluye diferencias emparejadas, interacciones y los casos donde se midieron ambas variantes. [Detalle de las cifras y abstenciones](Evaluacion394.csv) · [Alertas por archivo](Alertas394.csv) · [Resumen por subgrupo](Resultados394.json) · [Diagnóstico](Auditoria394.json).

## Qué aportó cada experimento

1. **[390 · Diseño factorial](Diseno390.md).** Se cruzaron intervenciones en las mismas manos. Hubo 959 archivos únicos. Dos entradas RGB diferentes acabaron en un mismo MP4. 394 se abstuvo en las dos. Con compresión fuerte, 12 de 192 pares seguían siendo iguales en todos los planos de imagen hasta completar 15 cuadros desde el cruce, frente a 0 de 192 con menor compresión. La diferencia de píxeles de los otros pares puede incluir artefactos. [Auditoría de píxeles](Pixeles390.json).
2. **[391 · Captura antes del códec](Color391.md).** En el banco histórico, guardar una muestra cada medio segundo y usar únicamente ventanas ya disponibles bajó el error óptico tardío de 1,206 a 0,394 puntos logarítmicos. El filtro retrospectivo de 1 Hz propagó hacia el pasado diferencias todavía inexistentes en 93 de 100 pares. El filtro causal evitó ese efecto en el piloto. Los formatos Swift y Python coincidieron en 600 paquetes. Sin prueba emparejada en el teléfono.
3. **[392 · Referencia exterior](Referencia392.md).** Se añadieron 16 variables para conservar la diferencia entre luz exterior, falange y color de 13 regiones. Usar solo el exterior fue inferior a la mezcla anterior. En el examen las cuatro redes con referencia exterior adicional y sin el reloj ordinal ordenaron correctamente 339 de 382 pares observables frente a 337 sin ella. Ambas variantes consiguieron 49 aciertos en la franja prioritaria. No se demuestra un beneficio independiente en el T90.
4. **[393 · Reconocimiento de falsos finales](nube/README.md).** Se entrenaron 16 redes con cuatro GPU NVIDIA L4 en Google Cloud. Las variantes con reloj ordinal tuvieron 42 y 44 aciertos, con seis y ocho falsas alarmas. Las variantes sin esa modificación tuvieron 49 aciertos y nueve alarmas cada una. El conjunto fijado antes del examen logró 50 y siete. Todas las variantes comparten supervisión del cruce por instante. La comparación no permite atribuir la mejora entera a una sola capa.
5. **[394 · Trayectorias alternativas](Decision394.md).** La estimación neuronal determinó el reloj. La reconstrucción de cinco familias de recuperación sirvió como comprobación y no cambió ninguna decisión en las 960 observaciones. El conjunto dio mayor puntuación a la recuperación en 337 de 382 pares con dos perfiles. En 47 de los 384 pares acertó la recuperación y rechazó su detención, frente a 29 con 376 y 36 con 388. Ordenar los dos ejemplos es una tarea más fácil que interpretar una sola toma.

### ¿Qué sucede si se conserva más información del color?

En [394b](Reloj394b.md) se puso a prueba el paso de mejor color a mejor tiempo con un lector auxiliar. En 100 manos históricas, el canal previo a la compresión a 4 Hz ordenó bien los 100 pares. Aun así, el error del reloj forzado subió de 0,824 a 0,874 s y las falsas alarmas en las 100 detenciones subieron de cuatro a ocho. Las predicciones se concentraron cerca del centro de los tiempos simulados. Este resultado de un canal y un lector distinto no forma parte del examen de 394.

## Decisión y siguiente prueba

Mantener congelada esta evaluación. Probaría un clasificador independiente del lado de 8 s que reciba el déficit por regiones y la evidencia de detención, con tres alternativas explícitas antes de permitir una cifra. Haría competir ese clasificador con una comprobación espacial de calidad en los casos donde el filtro actual descarta el tejido. Para la captura real, el contraste decisivo requiere perfil directo y MOV sincronizados del mismo iPhone, con un testigo de luz y registro de exposición. No se puede recuperar ese par a partir de un MOV. La prueba local del video de 3,94 s del usuario no obtuvo seguimiento suficiente para un tiempo. El material personal quedó fuera de la nube y del paquete.

Tres agentes colaboraron en el banco, la óptica y el laboratorio. Los 48.000 pasos en la nube costaron aproximadamente 0,32 USD de cómputo incluyendo espera, con la tarifa de referencia anterior y sin verificación de factura. No hubo cambios persistentes en los servicios o permisos inventariados del proyecto. [Registro y restauración](nube/Nube.json).

## Verificación técnica

Se completaron 51 pruebas de Python entre los seis módulos de prueba. Las [57 relecturas directas desde los MP4](Paridad394.json) reprodujeron las decisiones por lotes. La diferencia temporal máxima fue inferior a 0,000001 s. El laboratorio y el comparador de cuadros se probaron sin conexión a 390 y 1.200 píxeles de ancho. El comparador muestra 20 instantes del par de la mano 30501009 a dos niveles de compresión. El mapa amplifica diferencias RGB sin atribuirles una causa fisiológica. La tabla de resultados principales contiene las 960 observaciones, independientemente de la selección del comparador.

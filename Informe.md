# Capilar 2.1.5 · Medición en el pulpejo

**14 de diciembre de 2026 · Evaluación técnica para investigación**

En la serie nueva de simulaciones, Capilar recuperó seis tiempos y conservó todas las lecturas previas. Cinco de las seis incorporaciones cumplieron los criterios de posición y tiempo. **Los dos motores aceptaron por error los mismos dos controles de 1.020**. La precisión temporal media se mantuvo prácticamente igual. Falta una serie de grabaciones reales con presión directa, guantes y tiempos independientes para determinar el rendimiento en personas.

## Resultado principal

Se ejecutaron ambos motores sobre 1.740 vídeos nuevos, reservados para la comparación después de seleccionar la variante con los datos históricos. Se usaron 524 escenas de las mismas familias de simulación, con semillas diferentes. El motor recibió solo los vídeos. De las 208 escenas de maniobra proceden 720 vídeos. De las 316 escenas de control proceden 1.020. Los cambios de apariencia del operador comparten escena. No representan sujetos independientes.

| Indicador | Capilar 2.1.4 | Capilar 2.1.5 |
|---|---:|---:|
| Tiempo emitido | 350/720 (48,6 %) | 356/720 (49,4 %) |
| Reúne todos los criterios técnicos | 339/720 | 344/720 |
| Con guante simulado | 258/532 | 262/532 |
| Sin guante | 92/188 | 94/188 |
| Varios dedos | 174/376 | 177/376 |
| Guante y varios dedos | 131/292 | 134/292 |
| Falsos positivos | 2/1.020 | 2/1.020 |
| Error absoluto medio de las lecturas | 0,15677 s | 0,15676 s |
| Percentil 90 del error absoluto | 0,335 s | 0,342 s |
| Error mayor de 0,50 s | 11/350 | 12/356 |
| Círculo de medida invade al operador | 0/350 | 0/356 |

Los grupos de guantes y varios dedos se superponen. Se conservan exactamente los tiempos comunes. La cobertura aumenta 0,83 puntos porcentuales. Al remuestrear 5.000 veces las escenas completas dentro de cada lote y situación, el intervalo percentil del 95 % para la diferencia es de +0,28 a +1,53 puntos. En las lecturas completas la diferencia es de +0,69 puntos, con intervalo de +0,14 a +1,25. Estos intervalos describen esos simuladores. Dos errores observados en ambas versiones no demuestran equivalencia ni ausencia de riesgo en otras condiciones.

Se cuenta como falso positivo cualquier tiempo emitido en un control negativo. Una maniobra válida se considera cubierta si recibe tiempo. Para considerarla completa, el centro debe estar a un máximo de 0,35 radios del programado, el círculo debe permanecer fuera del operador y los errores de inicio y duración deben ser como máximo 0,10 s y 0,50 s respectivamente. Son tolerancias experimentales. Una lectura temporal inexacta en una maniobra positiva se registra por separado.

## Dónde falla

- En **banco5/0171**, con guante azul y recuperación asimétrica, ambos motores entregaron 0,857 s. El desacuerdo necesario para vetar la lectura no se sostuvo entre fotogramas consecutivos.
- En **sala5/0007**, con guante gris y dos dedos sobre fondo claro, ambos entregaron 1,532 s. La diferencia entre lados persistió 0,133 s y cambió de sentido.
- En **banco5/0386**, con tres dedos y guante azul, la nueva versión estimó 1,684 s. El retorno programado era 2,197 s. Esta incorporación supera por 0,013 s la tolerancia de error y se registra como incompleta.

Después de abrir la reserva se probaron vetos de 0,05 a 0,30 s sobre las 358 lecturas emitidas, incluidas las dos falsas. Acortar el requisito de discordancia a 0,20 s eliminaba 16 lecturas válidas y mantenía ambos errores. A 0,10 s se eliminaba un falso positivo y se perdían 59 lecturas. Se mantuvo el motor congelado. La reserva deberá tratarse como material de desarrollo en iteraciones futuras.

## Qué cambió en el programa

El temporizador sigue partiendo del primer movimiento de salida estimado del operador, aunque el pulpejo permanezca tapado. El contacto real puede cesar en otro momento. El programa registra además el primer cuadro despejado, el máximo óptico visible y el retorno interpolado al 90 % del cambio de color respecto a la meseta final. El período cubierto suma tiempo y no se rellena con muestras inventadas. No se fija una duración de compresión.

Una red local de segmentación comprueba la zona visible del dedo elegido por geometría. Si falla la detección del operador se comprueban dos imágenes previas y tres posteriores sobre el mismo eje. La red no elige el dedo por la intensidad del color ni modifica el reloj. En casos de discrepancia entre mitades se exige además concordancia de dos pares de discos opuestos y cuatro cuadrantes. El CSV identifica las lecturas que utilizaron estas comprobaciones.

En la serie histórica de 23.270 vídeos se reejecutaron los 2.058 rechazos de los tres tipos que pueden activar los cambios. Se conservaron las otras 21.212 decisiones. El primer ensayo ganó 149 maniobras y produjo un falso positivo. Al contrastar zonas opuestas y la fase final se ganaron 83 sin ese error. La versión elegida recuperó 26 maniobras más al reconocer mejor la salida lateral de piel y dejó el balance siguiente.

| Indicador histórico | 2.1.4 | 2.1.5 |
|---|---:|---:|
| Lecturas en maniobras | 4.873/9.360 | 4.982/9.360 |
| Completas | 4.721 | 4.828 |
| Guante y varios dedos | 1.081/2.414 | 1.116/2.414 |
| Falsos positivos | 0/13.910 | 0/13.910 |

Se recuperaron 62 lecturas inicialmente rechazadas por oclusión incierta, 26 por retirada lateral y 21 por desacuerdo de las mitades. Dos excedieron 0,50 s de error. Las cifras históricas reflejan el ajuste sobre escenarios conocidos.

## Segmentación y vídeos reales

Se seleccionaron 2.348 imágenes palmares de adultos de [11K Hands, de Mahmoud Afifi](https://sites.google.com/view/11khands/home). Tras filtrar contornos ambiguos se obtuvieron 2.456 recortes. Se entrenó con 1.793 recortes de 70 personas, se seleccionó el modelo con 315 de otras 10 y se probó en 348 de otras 15. Las etiquetas aproximan la silueta a partir de la punta y la articulación distal. Estos filtros favorecen los dedos fáciles de separar. No se usaron pulgares como objetivo de entrenamiento.

El solapamiento entre la predicción y la etiqueta, medido como intersección sobre unión, fue de 91,1 % en recortes limpios, 87,5 % con cambios de fondo y posición, 72,9 % con oclusión de piel simulada y 75,9–77,5 % con guantes simulados. El modelo aprende una región anatómica visible. Estas fotografías no contienen una referencia temporal de perfusión.

| Prueba con centros manuales aproximados | 2.1.4 | 2.1.5 |
|---|---:|---:|
| 65 puntos de desarrollo | 56 | 62 |
| 52 puntos adicionales de los mismos vídeos | 42 | 45 |
| [I-MICRO, con guante y lámina transparente](https://link.springer.com/article/10.1186/s13063-020-04549-y#MOESM1) | 38/40 | 39/40 |
| [Prueba de Allen, varios dedos sin guante y presión en la muñeca](https://www.handsurgeryresource.net/allen-test) | 60/77 | 68/77 |
| Total de marcas dentro del contorno | 98/117 | 107/117 |

Las filas por vídeo y por etapa describen los mismos 117 puntos. Ocho de las nueve incorporaciones usaron la máscara aprendida. En las marcas evaluadas ninguna región se asignó a otra punta más cercana. Quedaron diez centros sin localizar. Esta prueba no evalúa todos los píxeles ni todas las posibles marcas espurias.

Se reprocesaron 76 fuentes públicas previas sin emitir tiempo y se añadió el [vídeo abierto de Q-CRT](https://link.springer.com/article/10.1186/s40560-019-0382-4). En ese control sin guantes, con varios dedos, un dispositivo y vista dorsal, el motor no dio tiempo. El mapa de revisión inicial de 2.1.5 dibujaba 15 contornos en seis imágenes. Al exigir evidencia repetida de uñas vecinas en dos escalas se suprimieron esos contornos, conservando los 107 centros de los otros vídeos. Este último filtro se ajustó con el mismo vídeo de Q-CRT y solo controla el mapa de revisión.

No se encontró una nueva serie abierta que permitiera probar presión de dedo sobre el pulpejo con y sin guante, retirada visible y tiempo independiente. Por ejemplo, el [estudio de vídeo y NIRS](https://link.springer.com/article/10.1186/s40635-026-01001-4) emplea vidrio y ofrece las filmaciones previa solicitud. Las fuentes incompletas, de uña, pie, instrumento o ilustración se mantuvieron fuera de las maniobras positivas. La búsqueda no es exhaustiva. No se enviaron solicitudes ni datos a terceros.

## Interpretación y siguiente prueba

Más de la mitad de las maniobras simuladas nuevas quedó sin tiempo. La mejora de cobertura fue pequeña y el error temporal medio no mejoró de forma apreciable. Para evaluar la utilidad real hace falta una serie externa de presión directa con ambas condiciones de guante, varios dedos, iluminación diversa y distintos tonos de piel. Conviene marcar por separado el primer movimiento, el despeje, la zona realmente comprimida y el retorno de color, con evaluadores que no vean el resultado del algoritmo. Reservar personas, operadores y dispositivos completos para la evaluación final.

El programa es experimental. Estos resultados no demuestran precisión clínica, superioridad frente a profesionales ni seguridad para guiar decisiones asistenciales.

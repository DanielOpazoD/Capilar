# Capilar 174–178 · ¿Cuándo conviene seguir mirando?

[Laboratorio interactivo](Panel.html) · [Protocolo previo](Protocolo.md) · [Examen 179](Resultado.json) · [Reproducción](Reproducir.md)

**El 178 pasa a ser el candidato de investigación para la siguiente ronda.** Cumplió los criterios frente al 166 y al 172 en los 1.920 videos sintéticos nuevos. La ganancia de cobertura fue más clara que la de precisión. No se sustituyó el motor del iPhone ni se comprobó el rendimiento en pacientes.

## El resultado con todas las manos

Las 240 manos produjeron 864 recuperaciones y 1.056 controles. Hubo seis pérdidas de seguimiento, dos de ellas en recuperaciones. Un acierto exige una diferencia absoluta estrictamente menor de 0,50 s frente al T90 simulado. Precisión es la proporción de aciertos entre las cifras válidas. Cobertura es la proporción de las 864 recuperaciones con cifra válida. Un anuncio en un control o antes del cruce físico se cuenta como falso positivo. Una duración reconstruida demasiado corta puede constituir un error aunque se anuncie después del cruce.

| Lector | Cifras | Cobertura | Aciertos | Precisión | Error absoluto medio | Errores ≥1 s | Falsos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 136 | 194 | 22,5 % | 167 | 86,1 % | 0,274 s | 5 | 0 |
| 154 | 151 | 17,5 % | 133 | 88,1 % | 0,259 s | 3 | 0 |
| 166 | 149 | 17,2 % | 129 | 86,6 % | 0,251 s | 2 | 0 |
| 172 | 156 | 18,1 % | 132 | 84,6 % | 0,246 s | 2 | 0 |
| **178** | **175** | **20,3 %** | **152** | **86,9 %** | **0,239 s** | **2** | **0** |

El 178 acertó en el 17,6 % de todas las recuperaciones. Quedaron 689 sin cifra. El primer motivo de rechazo registrado fue incertidumbre óptica en 572, falta de corroboración en 98, geometría en 17 y pérdida de seguimiento en 2. Es el orden de las comprobaciones del programa. No identifica la causa física de cada rechazo.

El 136 sigue siendo una alternativa relevante. Aportó 15 aciertos adicionales frente al 178, a costa de tres errores grandes adicionales y mayor error medio. El 154 mantuvo la mejor precisión condicional. Cero falsos observados en estas condiciones no garantiza ausencia de riesgo. Las variantes de cada mano están correlacionadas.

| Banco, 172 → 178 | Cifras | Aciertos | Precisión | Error medio | Errores ≥1 s |
|---|---:|---:|---:|---:|---:|
| Principal, 384 recuperaciones | 91 → 103 | 76 → 85 | 83,5 → 82,5 % | 0,240 → 0,260 s | 1 → 2 |
| Deriva de luz, 96 | 8 → 13 | 5 → 11 | 62,5 → 84,6 % | 0,355 → 0,289 s | 0 → 0 |
| Reto de 6 a menos de 8 s, 384 | 57 → 59 | 51 → 56 | 89,5 → 94,9 % | 0,239 → 0,190 s | 1 → 0 |

La mayor debilidad sigue siendo llegar a medir. En el reto lento solo se midió el 15,4 % de las recuperaciones. El 94,9 % se refiere a las 59 que recibieron cifra. En el banco principal aumentaron los aciertos pero empeoraron la precisión y el error medio.

## De dónde viene la mejora

Frente al 172 hubo 24 incorporaciones con 20 aciertos, cinco pérdidas con un acierto y 151 casos comunes. En estos últimos los aciertos pasaron de 131 a 132 y el error medio de 0,235 a 0,234 s. La mayor parte de la mejora procede de la selección de casos. La vía de apoyo adicional acertó solo en dos de sus cinco cifras. Siete mediciones se adelantaron al menos medio segundo, frente a diez del 172. El error absoluto del origen fue de 0,010 s y el del instante final de 0,239 s. [Errores individuales y causas](Revision179.json).

Se hicieron 30.000 ponderaciones bayesianas por mano dentro de cada banco, con los mismos pesos para ambos lectores. En esta mezcla, la probabilidad estimada de mayor cobertura frente al 172 fue 99,9 %. La de mayor precisión fue 87,6 % y la de menor error medio 67,5 %. El intervalo creíble central del 95 % para el cambio en cobertura va de +0,85 a +3,76 puntos porcentuales. El de precisión va de −1,85 a +6,35 puntos. Solo el 38,7 % de las ponderaciones mejoró simultáneamente cobertura y precisión sin empeorar error medio ni tasa de errores grandes por recuperación. Esta última comparación es particularmente sensible a qué manos concentran los dos errores grandes. El remuestreo no infiere eventos nunca observados. [Resultados por pareja y distribución](Resultado.json).

## Los cinco desarrollos

**174 · Predicción de fecha.** Las [ocho redes recurrentes](train174.py) separan 38 intervalos de T90 y una posibilidad de no cruzar durante la observación. Se aprende la distribución completa para cada prefijo de descriptores. La parte futura es un pronóstico. Una consulta solo accede a la memoria de intervalos ya observados. Las cuatro familias combinan referencia común de luz y perturbación por compresión. Se usaron 6.968 perfiles sintéticos de entrenamiento, 480 de verificación y un conjunto auxiliar de pares de compresión.

**175 · Actualización de la evidencia.** El [filtro físico](Fisica176.md) mantiene 1.387 trayectorias posibles. Actualiza su peso con cada ventana y estima una deriva óptica por trayectoria. Conserva hipótesis de detención y de cruce tardío. La red aproxima probabilidades a partir de ejemplos. El filtro realiza inferencia bayesiana aproximada con un catálogo discreto y una verosimilitud robusta.

**176 · Reconstrucción inversa.** Se simula la evolución del déficit agregado de 13 zonas con demoras, pausas, rebote y estancamiento. Se contrasta lo previsto con una estimación óptica del tejido. La reconstrucción se limita al déficit y a una deriva latente. No recupera la iluminación real ni renderiza de nuevo cada píxel. Al calibrar la distribución con el banco 149, la mezcla elegida fue 50 % red y 50 % filtro. Ambos ven las mismas observaciones. Promediarlos evita multiplicar testimonios correlacionados como si fueran independientes.

**177 · Valor de esperar.** La [regla experimental](decision177.py) se ajustó con ganancias reales al esperar medio segundo en el banco 161. En el examen hubo 923 recomendaciones de esperar entre 68.904 oportunidades solapadas. La utilidad subió en 180, bajó en 14 y quedó igual en 729. La ganancia media en las recomendadas fue 0,154 puntos antes del costo supuesto de 0,010. Estas unidades dependen de las preferencias explícitas del protocolo. Ninguna de las 72.732 ventanas simuló un anuncio previo o en un control, pero solo 82 tomas llegaron alguna vez a propuesta puntual por esta vía. Es una evaluación de pasos individuales y no mide una política completa en vivo. El lector final revisa la toma al cumplirse 9,9 s desde la retirada estimada. El seguimiento anatómico usa la grabación completa.

**178 · Imagen frente al reloj.** El [contraste](Contrastes.json) incluye los 1.914 perfiles completos, también los controles y los rechazos. El reloj aprende frecuencias de duración en desarrollo. El segundo observador añade disponibilidad de señal y calidad del registro, sin color. Brier resume el error cuadrático de probabilidad, y RPS promedia ese error sobre los cortes de la distribución temporal. Un valor menor es mejor.

| Información | Brier de cruce ya ocurrido | Brier al horizonte | RPS de fecha |
|---|---:|---:|---:|
| Reloj | 0,12425 | 0,24757 | 0,12425 |
| Calidad del seguimiento | 0,12410 | 0,24731 | 0,12412 |
| Red | 0,07487 | 0,21052 | 0,09172 |
| Filtro físico | 0,08230 | 0,21376 | 0,09648 |
| Mezcla | 0,07258 | 0,20621 | 0,08972 |

La mezcla redujo el Brier del cruce un 41,6 % frente al reloj. Mejoró en 205 de las 239 manos con perfil frente al reloj y en 132 frente a la red sola. El resto de la mejora del lector depende del [reloj final](reloj178.py), que corrige la estimación con los relojes 136 y 154 y conserva requisitos ópticos, de persistencia y de anatomía. La penalización de la corrección se eligió dejando una campaña de desarrollo fuera cada vez. Los umbrales de corroboración se exploraron con los mismos bancos de desarrollo, incluidos fallos conocidos. La [alternativa inicial](Alternativa.json) y la [regla seleccionada](Desarrollo.json) registran ese proceso. Se congelaron antes del examen mediante el [sello](Sello.json). Los controles históricos que fallaban en 161 y 167 quedaron sin cifra en desarrollo.

## Lo que la cámara no permite saber

De las 384 parejas lentas, 37 permanecían idénticas en los píxeles hasta el T90 y 85 en los 66 descriptores disponibles. Nueve parejas aún tenían los mismos descriptores medio segundo después. En una mano, una recuperación de 6,54 s y una detención produjeron el mismo MP4 hasta el último byte. El lector estimó la misma probabilidad de cruce, 55,4 %, y se abstuvo en ambas. Los dos casos se mantuvieron en los denominadores. [Integridad del examen](banco/Integridad.json) · [Diferencias por prefijo](banco/Prefijos.json).

A propuesta de [Gemini Neon](Neon.md), se intervino la continuación de 192 perfiles lentos en tres momentos distintos, manteniéndola fija o aplicando una deriva de luz común. Las probabilidades anteriores al cambio permanecieron idénticas. Al congelar después de 5,875 s, la probabilidad media final de cruce bajó de 46,7 % a 17,1 %. Añadir deriva la llevó a 19,5 %. Se modificaron descriptores, sin volver a realizar el seguimiento desde el video. Son pruebas de sensibilidad sobre las mismas tomas.

## Qué conviene probar después

En una [comparación exploratoria posterior](Sensibilidad.json) sobre las mismas 175 admisiones, la mediana de la mezcla logró 162 aciertos con cuatro errores ≥1 s. La ventana de un segundo con mayor probabilidad consiguió 159 y tres respectivamente. El lector fijado logró 152 y dos. No se sustituyó la fecha tras consultar el examen. El siguiente experimento debería aprender en manos distintas cuándo las fechas extremas vuelven poco fiable la mediana y cuándo conservar la corrección del 178. También conviene aislar la pérdida de información entre los píxeles y los descriptores y repetir la comparación en captura física.

Los intervalos nominales del 90 % de la mezcla contienen 173 de 175 referencias, con anchura media de 1,80 s. Se calcularon condicionando a que hubiera cruce, antes de la corrección puntual. Parecen demasiado amplios en el subconjunto seleccionado. No constituyen incertidumbre calibrada por paciente.

## Ejecución y límites

Se completaron 21.600 pasos en cuatro tareas L4 de Google Cloud con ocho redes de 132.780 parámetros. Los entrenamientos llegaron a solaparse en tres tareas. El costo estimado de esta ronda con compilación y esperas fue de 0,33 USD. El acumulado estimado desde el ciclo 77 es 22,56 USD de los 100 USD autorizados. La factura final puede variar. Se verificó el retiro de recursos y la restauración de permisos y servicios. [Registro de nube](nube/README.md).

Las [32 relecturas desde MP4](Relectura.json) coincidieron en todas las decisiones, con diferencias inferiores a una millonésima de segundo. Las repeticiones y las variantes de una mano no son sujetos adicionales. Este estudio no permite inferir superioridad sobre observadores humanos ni rendimiento en grabaciones clínicas.

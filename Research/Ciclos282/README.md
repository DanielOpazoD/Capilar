# Capilar 282–286 · ¿Cuánto podemos confiar en el final del relleno?

[Explorar los resultados](Panel.html) · [Laboratorio de cámara](captura/Laboratorio286.html) · [2.304 videos en CSV](Tomas.csv) · [Mediciones adicionales](Adicionales.csv) · [Reproducción](Reproducir.md)

**Decisión de investigación. Se conserva Capilar 244.** El candidato 286 añadió cinco mediciones en cinco manos nuevas. Las cinco acertaron. Sin embargo, volvió a aparecer un falso positivo con movimiento en el archivo histórico. El error medio del examen principal también aumentó ligeramente. En una prueba adicional de iluminación, ambas versiones emitieron cifras en ocho controles detenidos. La aplicación mantiene su lector habitual. La nueva calibración instrumental solo afecta al laboratorio opcional.

## ¿Cuántos videos se interpretaron?

El simulador generó 2.304 videos de 288 manos nuevas. El examen principal aportó 864 recuperaciones y 1.056 controles. La confirmación aportó 192 recuperaciones lentas y 192 controles. Las 16 tomas sin perfil permanecen en los denominadores. Los videos de la misma mano están relacionados.

| Recuperaciones | Lector | Con cifra | Cobertura | Aciertos | Precisión | Error absoluto medio |
|---|---:|---:|---:|---:|---:|---:|
| Examen completo | 244 | 191/864 | 22,11 % | 178 | 93,19 % | 0,2095 s |
| Examen completo | 286 | 195/864 | 22,57 % | 182 | 93,33 % | 0,2105 s |
| Lentos del examen | 244 | 98/480 | 20,42 % | 90 | 91,84 % | 0,2312 s |
| Lentos del examen | 286 | 102/480 | 21,25 % | 94 | 92,16 % | 0,2322 s |
| Lentos de confirmación | 244 | 39/192 | 20,31 % | 33 | 84,62 % | 0,2845 s |
| Lentos de confirmación | 286 | 40/192 | 20,83 % | 34 | 85,00 % | 0,2817 s |
| Lentos de ambos bancos | 244 | 137/672 | 20,39 % | 123 | 89,78 % | 0,2464 s |
| Lentos de ambos bancos | 256 | 139/672 | 20,68 % | 126 | 90,65 % | 0,2478 s |
| Lentos de ambos bancos | 280 | 139/672 | 20,68 % | 125 | 89,93 % | 0,2479 s |
| Lentos de ambos bancos | 286 | 142/672 | 21,13 % | 128 | 90,14 % | 0,2461 s |

Se exige un error absoluto inferior a 0,5 s para un acierto. La precisión es la proporción de aciertos entre cifras válidas. La cobertura usa todas las recuperaciones como denominador. En conjunto, **128 de 672 rellenos lentos recibieron un tiempo acertado (19,05 %)**. La diferencia agregada de error frente a 244 es inferior a un milisegundo. El mayor error entre las cinco mediciones adicionales fue de 0,496 s, muy próximo al límite.

El T90 de referencia es el tiempo programado hasta recuperar el 90 % del color del pulpejo desde que empieza a retirarse el operador. La decisión es retrospectiva a los 9,9 s de la retirada estimada. Desde 8 s el resultado se comunica como ≥8 s. Las tablas conservan el valor interno para el análisis. Una abstención no indica relleno prolongado. Un falso positivo es emitir en un control o decidir antes del cruce real. Asignar una fecha retrospectiva equivocada a un cruce ya ocurrido se contabiliza como error temporal.

## Dónde quedan los errores

| T90 programado | Recuperaciones | Con cifra 286 | Aciertos |
|---|---:|---:|---:|
| 6 a <6,5 s | 170 | 39 | 33 |
| 6,5 a <7 s | 162 | 25 | 25 |
| 7 a <7,5 s | 172 | 45 | 41 |
| 7,5 a <8 s | 168 | 33 | 29 |

Los 14 errores de al menos 0,5 s eran cifras heredadas de 244. Siete se adelantaron y siete se retrasaron. Corregir solo el inicio manteniendo el final estimado dejó los 14 fuera de tolerancia. Dos tuvieron errores de 1 s o más. En 424 de las 530 abstenciones lentas el primer bloqueo fue la falta de respaldo previo o regional. Otras 74 quedaron fuera del especialista y 32 presentaron problemas de geometría o seguimiento. Los motivos pueden solaparse.

De 640 pares lentos con una toma de recuperación y otra detenida, 286 acertó la primera sin publicar la segunda en 122. Con guante fueron 65/328 y sin guante 57/312. Los subconjuntos no están emparejados entre sí para aislar el efecto del guante. En los [pares](Pares287.json) se incluyen también los de movimiento y los más próximos al 90 %. El [estudio de visibilidad](banco/Visibilidad.md) muestra que la separación de color suele crecer tras el cruce. Restar siempre el color de la falange disminuyó la coincidencia tardía con la referencia en ambos bancos.

## La prueba que impidió adoptar el modelo

| Prueba | 244 | 286 |
|---|---:|---:|
| FP en los 1.248 controles nuevos originales | 0 | 0 |
| FP en el archivo de 31.680 videos | 5 | 6 |
| FP en 48 controles recodificados sin rampa | 0 | 0 |
| FP en los mismos 48 con rampa de color | 8 | 8 |

La [pareja 303](Centinela287.json) compara dos videos sintéticos de la misma mano en movimiento. El que recupera llega al 90 % a los 7,974 s. El otro se detiene en 89,9886 %. Los primeros píxeles distintos aparecen a los 8,067 s. El lector se abstuvo en la recuperación y, al revisar el video completo, asignó al control un cruce a los 7,078 s. El promedio de las seis últimas ventanas corregidas fue 96,36 % en la recuperación y 96,83 % en la detención. El modelo invirtió el orden. Los relojes compartieron un sesgo que su concordancia interna no detectó.

El archivo se usó para detectar regresiones. Incluye escenarios que ya inspiraron hipótesis, por lo que no es otro examen independiente. En él se pasó de 3.373 a 3.427 cifras válidas, de 3.132 a 3.174 aciertos y de 18 a 21 errores grandes. El error medio absoluto pasó de 0,2008 a 0,2035 s. La proporción de aciertos entre las cifras válidas adicionales del archivo fue 42/54, inferior al 5/5 observado en las manos nuevas.

## Luz y movimiento requieren comprobaciones distintas

Se añadieron una rampa de hasta +4 % de rojo y −4 % de verde y una recodificación neutra a los mismos 48 controles de 12 manos, en copias separadas. Las ocho alarmas de la rampa coincidieron por identidad en ambos lectores y afectaron a cuatro manos. Estas copias no se sumaron al examen principal.

Después de conocer ese fallo se realizó una [prueba exploratoria](Vigia287.json) sobre el color de las cuatro esquinas. Se marcaron cambios del cociente rojo/verde de más del 3 % en el mismo sentido en al menos tres esquinas entre dos ventanas. La regla detectó los 48 controles alterados, ninguno de los 48 recodificados sin rampa y ninguna toma original con registro en confirmación. La [extensión del experimento](Luz287.json) también marcó las 48 recuperaciones sometidas a esa misma rampa. Entre los 1.906 originales registrables del examen marcó 43 videos. Usarla como veto habría eliminado cuatro aciertos y no habría detectado el fallo por movimiento de la pareja 303. Por eso queda como indicador de cambio ambiental para investigar, fuera del lector. La prueba sugiere evaluar una corrección adaptativa de ganancia y exigir evidencia de que los testigos realmente acompañan al pulpejo.

## Qué aportaron los cinco ciclos

1. **282 · Nivel absoluto.** En Google Cloud se entrenaron ocho redes con cuatro NVIDIA L4, dos réplicas de cada estrategia y 25.600 pasos totales. Con los perfiles de selección 143, añadir el nivel medio y el absoluto al contraste pasó de 299 a 310 aciertos en 478 rellenos lentos. Las señales altas en controles bajaron de 14 a 8, con tres identidades nuevas. Son salidas brutas de una familia. El lector combina las cuatro y comprueba el cruce. [Entrenamiento y variación entre réplicas](nube/README.md).
2. **283 · Error compartido.** Una regresión robusta aprende a corregir el déficit a lo largo de la trayectoria. En los 668 lentos con perfil, el promedio del valor absoluto del sesgo por video en el tramo 80–98 % bajó de 2,45 a 2,42 puntos porcentuales. En los 142 publicados subió de 1,30 a 1,32. En 65 tomas ambos canales se equivocaron en el mismo sentido por al menos dos puntos pese a discrepar entre sí menos de uno.
3. **284 · Reconstrucción retrospectiva.** Se estimó la distribución del error temporal y se comparó el tiempo propuesto con cruces antes y después de corregir el color. Se exigió persistencia por encima del 90 % en el ajuste isotónico. Las fechas de 244 se conservaron porque recalcularlas empeoró el desarrollo. El nuevo ajuste de fecha no explica por sí solo la mejora. Los cinco casos añadidos también habrían acertado con su tiempo base. En las cuatro altas del examen, el ajuste elevó el error medio de 0,210 a 0,256 s.
4. **285 · Intervalos.** Se usaron los residuos máximos por mano en 167, separados por duración estimada, con objetivo del 90 %. Cubrieron 98/102 tiempos del examen y 32/40 de confirmación. En conjunto fueron 130/142, con anchura mediana de 1,003 s. Solo en 46 de 55 manos con cifras quedaron cubiertas todas las mediciones lentas. La cobertura del 80 % en confirmación muestra que el objetivo no se sostuvo. En las cinco nuevas la anchura mediana fue 1,866 s. Los intervalos describen incertidumbre temporal condicionada a emitir y no certifican que el cruce exista.
5. **286 · Captura directa.** La vía de laboratorio en iOS incorporó calibración tonal separada y seis testigos. En siete trayectorias ópticas comparables, el error medio bajó de 1,263 a 0,153 s. Hubo un cruce espurio en cinco controles con la vía calibrada. Una curva de cámara diferente llegó a empeorar el error. El [visor instrumental](captura/Laboratorio286.html) explica cómo dos causas físicas producen la misma señal central. El iPhone estaba desconectado. Las pruebas se hicieron en el Mac con VideoToolbox y fotodiodo simulado. Se compiló iOS sin firma y no se instaló en un teléfono.

## Trazabilidad

El [protocolo](Protocolo.md), la [decisión previa](Decision.md) y el [sello](Sello.json) separan el desarrollo y la evaluación. El entrenamiento utilizó 125, 131 y 137. La selección neuronal usó 143. La política se contrastó fuera de campaña en 149, 155 y 161. La reserva 2.1.5 quedó excluida. El archivo [Resultado.json](Resultado.json) incluye 30.000 reponderaciones por mano y familia. La [auditoría](Auditoria.json) cotejó 864 parejas y la [relectura](Relectura.json) reprodujo las decisiones de 49 MP4 con diferencia máxima inferior a 0,000004 s. Se documentaron las [consultas a Claude y Gemini](Colaboracion.md).

El cómputo y la construcción de esta ronda se estiman en USD 0,55 incluyendo esperas. Acumulado estimado de USD 30,23 del límite de USD 100. Se comprobaron el cierre y los permisos temporales. La imputación final de créditos depende de la facturación. Todo el examen es sintético. No hay validación clínica ni evidencia de superioridad sobre observadores humanos.

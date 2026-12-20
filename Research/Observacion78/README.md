# Capilar 78 · ¿Qué impide medir el final del relleno?

**Decisión de investigación.** Conservar 77C como referencia experimental. La nueva vía recuperó una lectura correcta y mantuvo los cinco falsos positivos. No cumplió el criterio completo porque aumentó el error medio en 0,00098 s. La ganancia es compatible con azar. La aplicación distribuida y la reserva 2.1.5 quedaron intactas.

[Explorar el panel](Panel.html) · [Diseño previo](Diseno.md) · [Toma real](Realismo.md) · [Replicar](Reproducir.md)

## Prueba principal con video

Se mide desde el primer movimiento de retirada hasta recuperar el 90 % de la señal del pulpejo. La referencia es la del simulador. Una cifra es válida si hubo cruce y ya ocurrió cuando se emitió. Se considera acierto si además el error absoluto es estrictamente inferior a medio segundo. Una emisión anticipada también contaría como falso positivo. No hubo anticipos en esta prueba.

200 manos simuladas nuevas aportaron 1.200 películas originales con 400 cruces y 800 controles. Se agregaron 1.040 variantes ópticas negativas dependientes de esas mismas manos. Las 2.240 filas se evaluaron en los tres lectores. El comparador primario 77C es la opción conservadora de 77.

| Lector | Cifras válidas / 400 | Cobertura | Aciertos / válidas | Aciertos / todos los cruces | Error absoluto medio | Falsos / 1.840 |
|---|---:|---:|---:|---:|---:|---:|
| 76 | 44 | 11,00 % | 33/44 · 75,0 % | 8,25 % | 0,3949 s | 5 |
| 77C | 45 | 11,25 % | 34/45 · 75,6 % | 8,50 % | 0,3937 s | 5 |
| 78 | 46 | 11,50 % | 35/46 · 76,1 % | 8,75 % | 0,3947 s | 5 |

De las 51 cifras que emitió 78, 35 fueron aciertos, 11 tuvieron un error de medio segundo o más y 5 correspondieron a controles. La fracción de aciertos entre **todas las cifras emitidas** fue 68,6 %. El error medio se calcula exclusivamente donde existe referencia temporal válida.

El caso nuevo fue una recuperación sin guante de 1,283 s. El lector encontró el inicio correcto y estimó 1,722 s, con 0,439 s de error. La emisión llegó 9,90 s después de la retirada. Esta ampliación funciona retrospectivamente. La cobertura aumentó 0,25 puntos porcentuales, con intervalo del 95 % de 0 a 0,75 puntos y cambio de error medio entre −0,00166 y +0,00562 s en 10.000 remuestreos por mano. La segunda serie de 100 manos no aportó otra ganancia.

Los cinco falsos de 77C persisten en las mismas cinco manos. Uno corresponde a una detención suave, dos a variaciones cromáticas, uno a una imitación óptica y otro a un pulso local. Observar cero falsos **nuevos** en 200 manos deja un límite superior unilateral del 95 % de 1,49 % por mano bajo independencia entre manos de este simulador. Ese límite no mide el riesgo clínico ni el total de falsos.

| T90 asignado | Cruces | Cifras válidas de 78 | Aciertos | Cobertura |
|---|---:|---:|---:|---:|
| Menos de 3 s | 67 | 16 | 15 | 23,9 % |
| 3 a menos de 6 s | 133 | 20 | 12 | 15,0 % |
| 6 a menos de 8 s | 109 | 8 | 7 | 7,3 % |
| 8 s o más | 91 | 2 | 1 | 2,2 % |

Se consiguieron 12/202 cifras con guante y 34/198 sin guante. La diferencia es descriptiva. No se aisló el efecto del guante de la geometría y la cámara.

## Qué aprendimos de las cinco hipótesis

1. **Acceder antes del filtro de contraste.** Había perfil previo en 274 de 400 cruces. Ahora es posible examinar 396. La ruta recuperada también admitió al análisis 1.150 controles. De esos 122 cruces recuperados solo uno llegó a una cifra y ninguno de esos controles se convirtió en falso. Acceder a más tejido resuelve una parte pequeña de la decisión final.
2. **Distinguir luz de tejido.** Se generaron 3.000 familias de señales en 13 zonas, cada una con un cruce y tres controles relacionados. En 2.168 familias las señales de recuperación y detención eran idénticas hasta los 3 s. En un control límite adicional, una luz que cancela exactamente la diferencia deja idénticos los datos a cualquier plazo por construcción. Resolver ese par requiere otra observación. En otros ejemplos sí hay información aprovechable.
3. **Aprender cuánto se alcanzó a observar.** La máscara explícita mejoró la estimación de la probabilidad de cruce en ventanas cortas. La prueba de sustitución de datos futuros dejó las predicciones invariantes en los cuatro cortes ensayados. A los 9,75 s funcionó mejor el entrenamiento con tomas completas. Terminar la toma según el color aparente empeoró el Brier de 0,144 a 0,160 frente a permutar los mismos plazos. La selección cambia también la prevalencia de cruce. Es un ensayo simulado de conducta del operador.
4. **Realismo y retirada.** La pista automática de movimiento quedó a menos de 0,10 s del inicio conocido en 200/200 clips sintéticos, con 0/200 propuestas en recortes sin nueva retirada. En la toma humana propuso 1,702 s frente a 1,802 s de la lectura visual. Ya había contacto al comenzar, faltaba el reposo inicial y solo quedaban 1,80 s tras el movimiento. El lector se abstuvo. La cercanía al techo digital del rojo resultó mucho mayor que en la simulación y dependió de la decodificación. Reconstruir artificialmente el rojo aumentó la confianza en controles negativos. Se descartó para emitir cifras.
5. **Comprobar la transferencia.** Las 12.000 secuencias de señal omiten las dificultades de seguimiento, cámara e identificación. Se evaluaron por separado de los 2.240 registros de video. En 22 MP4 se repitió la lectura individual con la decisión histórica inicial heredada. Coincidieron las decisiones y las cifras dentro de un fotograma, incluido el caso recuperado. El único video humano sirvió para estudiar la captura y carece de T90 independiente. Queda pendiente comprobar la transferencia a personas.

### Probabilidad de que el cruce ya haya ocurrido

El Brier es el promedio del error cuadrático de la probabilidad. Menor es mejor. Cada fila usa las mismas señales para las tres familias. La columna constante emplea la prevalencia del propio ensayo. Los plazos tienen prevalencias diferentes.

| Observación | Constante | Toma completa | Máscara | Máscara y luz |
|---|---:|---:|---:|---:|
| 3 s | 0,057 | 0,165 | 0,047 | 0,046 |
| 5 s | 0,094 | 0,152 | 0,069 | 0,069 |
| 7 s | 0,132 | 0,183 | 0,100 | 0,102 |
| 9,75 s | 0,188 | 0,152 | 0,157 | 0,163 |

A 5 s, añadir perturbaciones de luz al entrenamiento con máscara redujo de 24 a 12 las activaciones internas en detenciones con luz, pero también bajó de 109 a 77 las activaciones correctas. Aquí se miró una probabilidad interna ≥90 %. Ese umbral de confianza es distinto del 90 % de recuperación del color. Estas activaciones se midieron antes de autorizar una cifra.

## Diagnóstico posterior y siguiente experimento

En los 200 rellenos de 6 s o más, 10 cifras se heredaron. De los 190 restantes faltó perfil en 2, falló la calidad en 2, se descartaron 139 por la evidencia de las redes y 47 por el umbral final. Entre los 139, en 83 la distribución temporal fue demasiado dispersa, en 73 hubo confianza insuficiente de que ya se hubiera producido el cruce y en 59 los relojes discreparon. Estas causas se superponen. Bajar solo el umbral final dejaría intactos los 139 y afectaría a 264 controles de todas las duraciones que llegaron a esa etapa.

Aplicar la nueva regla como veto descartaría también las 45 cifras válidas heredadas. Se ensayó por separado una corrección temporal aprendida de 79 cifras históricas. Ganó un acierto y perdió dos, con un error medio de 0,3957 s. Se descarta. Esta exploración se fijó después de sellar la prueba principal y antes de obtener sus métricas.

**Prioridad siguiente.** Separar la evidencia de que ocurrió el cruce de la incertidumbre sobre su instante. Probar un reloj para curvas lentas con una distribución del tiempo restante que contemple las tomas que terminan antes del cruce. Comparar en manos nuevas con y sin una máscara de recorte por canal y zona, calculada antes de promediar los píxeles. Mantener controles de detención y de luz local. Antes de proponer un cambio clínico hace falta una serie real con referencia óptica sincronizada, contacto sin blanqueamiento comprobado y variaciones programadas de luz. La frontera entre el 89 y el 90 % no queda establecida clínicamente por estos ensayos.

## Ejecución y trazabilidad

Fable 5.2 en máximo y Gemini Neon en xhigh revisaron el plan antes de las métricas. De sus objeciones se incorporaron el corte dependiente del color, el análisis por mano y el contraste separado de señal y video. La comparación emparejada con referencia física humana sigue pendiente.

En Google Cloud se entrenaron 27 redes en 9 tareas con GPU, 3 RTX PRO 6000 Blackwell y 6 L4. El máximo concurrente fue de 6. Las 6.804.000 presentaciones en 81.000 pasos reutilizaron 7.104 secuencias de entrenamiento. Otras 1.248 se usaron para verificación. La comparación de video y la revisión de la toma personal fueron locales. Se retiraron los recursos temporales y se verificó la restauración de servicios y permisos. Estimación de cómputo de USD 1,21 a 1,72 según [Cloud Run](https://cloud.google.com/run/pricing) y [Cloud Build](https://cloud.google.com/build/pricing), sin almacenamiento, tráfico o impuestos. Pendientes el cargo efectivo y la imputación a créditos.

Se selló el lector en Git en `57bb34b`. Al generar las tablas falló el orden de etiquetas de guante ausentes y booleanas. [El adaptador](informe78.py) ordena solo esas claves de presentación como texto. Se conservó el archivo sellado y se repitió el examen sin cambiar pesos, reglas ni datos.

[Resultados](Resultados.json) · [Filas](Comparacion.csv) · [Riesgo](Riesgo.json) · [Motivos de rechazo](Diagnostico.json) · [Señales](Escalera.json) · [Corrección descartada](Secundario.json) · [GPU](Nube.json)

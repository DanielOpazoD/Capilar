# Capilar 204–208 · ¿Cuándo se puede confirmar el T90?

[Panel interactivo](Panel.html) · [1.920 tomas en CSV](Tomas.csv) · [Protocolo](Protocolo.md) · [Resultados](Resultado.json) · [Reproducción](Reproducir.md)

**Decisión. El 208 sigue en investigación.** Recuperó más mediciones de 6 a 8 s y no emitió falsos positivos en los cuatro bancos. En el conjunto principal perdió 21 aciertos y subió el error medio. La aplicación de iPhone y macOS permanece sin cambios. Todo el examen usa videos sintéticos. No se ha establecido equivalencia con flujo sanguíneo, referencia clínica ni rendimiento humano.

El reloj comienza cuando el operador empieza a retirar el dedo. El T90 corresponde a la recuperación del 90 % del cambio de color programado en el pulpejo comprimido. El lector retrospectivo espera 9,9 s desde la retirada estimada. La salida individual agrupa los valores desde 8 s. Las tablas conservan el tiempo interno para auditar el error.

## Examen 209

El [banco nuevo](banco/README.md) contiene 864 recuperaciones y 1.056 controles en 240 manos. Se obtuvieron 1.902 perfiles. Las 18 pérdidas de seguimiento incluyen ocho recuperaciones. Se conservan los denominadores completos.

| Lector | Tiempos válidos | Cobertura | Aciertos <0,50 s | Precisión temporal | Error absoluto medio | Errores ≥1 s | Falsos positivos |
|---|---:|---:|---:|---:|---:|---:|---:|
| 178 | 182 | 21,1 % | 158 | 86,8 % | 0,231 s | 1 | 0 |
| 182 | 191 | 22,1 % | 166 | 86,9 % | 0,226 s | 1 | 0 |
| 190 | 194 | 22,5 % | 171 | 88,1 % | 0,221 s | 1 | 0 |
| 196 | 194 | 22,5 % | 172 | 88,7 % | 0,214 s | 1 | 0 |
| 202 | 191 | 22,1 % | 173 | 90,6 % | 0,210 s | 0 | 0 |
| 208 | 170 | 19,7 % | 152 | 89,4 % | 0,218 s | 0 | 0 |

Cobertura es la fracción de las 864 recuperaciones con cifra válida. Precisión temporal es la fracción de cifras válidas con error absoluto inferior a medio segundo. Un anuncio en un control o antes del cruce real cuenta como falso positivo. Una fecha mal calculada que se anuncia después del cruce se evalúa por su error. El 208 dio una cifra correcta en 152 de las 864 recuperaciones (17,6 %) y obtuvo al menos una cifra válida en 72 de las 240 manos. Cero falsos observados no garantiza riesgo cero.

### De dónde viene el cambio

| Tiempo real | Recuperaciones | Cifras 202 → 208 | Aciertos 202 → 208 |
|---|---:|---:|---:|
| Menos de 3 s | 126 | 63 → 28 | 58 → 26 |
| 3 a menos de 6 s | 162 | 41 → 30 | 33 → 23 |
| 6 a menos de 8 s | 480 | 84 → 110 | 79 → 101 |
| Desde 8 s | 96 | 3 → 2 | 3 → 2 |

Dentro de las 480 recuperaciones de 6 a menos de 8 s hay un reto de 384 con cambios controlados de contraste e iluminación. En ese reto la cobertura subió de 18,75 % a 25,00 % y los aciertos de 69 a 89. La precisión bajó del 95,8 % al 92,7 % y el error medio subió de 0,182 a 0,213 s. En contraste base se obtuvieron 11 aciertos en 192 recuperaciones. Con contraste aumentado se lograron 78 en 192. El simulador modifica la señal del tejido, lo que no equivale a aumentar la exposición del teléfono.

Con 30.000 remuestreos bayesianos por mano, el intervalo central del 95 % para el cambio de cobertura global fue de −4,83 a −0,07 puntos porcentuales. Para la precisión fue de −5,35 a +3,23 puntos. En el análisis exploratorio del reto lento, el intervalo de cobertura fue de +3,21 a +9,82 puntos y el de precisión de −9,17 a +0,51 puntos. Las comparaciones se refieren a esta mezcla de manos sintéticas.

En los 138 casos comunes ambos lectores acertaron 125 veces. El error medio pasó de 0,194 a 0,196 s. El 208 agregó 32 mediciones con 27 aciertos y retiró 53 con 48 aciertos. En las 53 retiradas, la red asignó al menos un 1 % a la ausencia de cruce. En 23 fue la única condición de exclusión identificada. En 35 de las 53 el T90 real era menor de 3 s. El error absoluto medio al fechar la retirada fue de 0,010 s entre las 170 mediciones. Los 18 fallos temporales permanecían incluso al comparar el instante final absoluto. [Selección y fechas](Balance.json) · [Filtros que intervinieron](Motivos.json).

## Lo aprendido en cinco ciclos

* **204.** Las ocho redes estiman el déficit de color en 38 ventanas y dos extremos de incertidumbre. El ajuste en 167 usa el máximo error normalizado de las cinco ventanas finales por mano. En 209 la banda cubrió simultáneamente todos esos valores evaluables en 220 de 238 manos (92,4 %). Su anchura media fue de 23,2 puntos de color. Con tal anchura no se puede garantizar la distinción entre 89 y 90 %. Esta banda tampoco estima segundos de error.
* **205.** Se midió cuánta variación de color persiste tras descontar dos referencias de luz y cuánto cambia una fecha auxiliar al retirar sucesivamente cada una de 13 zonas. Esos descriptores se usan junto a la evidencia previa. Su contribución individual no quedó aislada. [Método](rasgos205.py) · [Consulta a Gemini Neon](Consulta.md) · [Respuesta](Neon.md).
* **206.** El detector de detenciones cercanas distinguió los 597 controles del 85 a menos del 90 % con perfil de las 856 recuperaciones con perfil con un área ROC de 0,869. Ninguno de esos controles recibió cifra. Las etiquetas provienen del simulador. La cercanía estimada no constituye una garantía individual.
* **207.** Se entrenaron cuatro variantes con dos réplicas cada una. El error al fechar todos los positivos con perfil, antes del filtro, fue de 0,664 s con referencias fijas, 0,650 s con integración adaptativa, 0,658 s con penalización adicional de detenciones y 0,673 s combinando ambas. El promedio de redes alcanzó 0,631 s. El error de Brier de cruce fue respectivamente 0,126, 0,129, 0,131, 0,132 y 0,124. La penalización adicional no mejoró de forma consistente las dos tareas. [Detalles del entrenamiento](nube/README.md).
* **208.** La misma prueba de existencia de cruce rige para las decisiones heredadas y nuevas. El [ajuste de desarrollo](Desarrollo.json) ya anticipaba la caída de cobertura. Se mantuvo la [política sellada](Sello.json) para medir el efecto completo. El clasificador de cruce combinado obtuvo un área ROC de 0,917, Brier de 0,117 y error de calibración en diez grupos de 0,026. Estas cifras globales pueden ocultar fallos cerca del umbral exigido para emitir una cifra.

## Pruebas fuera del examen principal

| Banco | Cruces / controles | Aciertos / cifras 202 | Aciertos / cifras 208 | Falsos 202 → 208 |
|---|---:|---:|---:|---:|
| Frontera nueva | 64 / 192 | 18 / 20 | 19 / 22 | 0 → 0 |
| Histórico 185 | 96 / 96 | 17 / 17 | 21 / 21 | 0 → 0 |
| Histórico 203 | 864 / 1.056 | 148 / 158 | 122 / 134 | 1 → 0 |

En frontera hubo un error ≥1 s del 208 frente a ninguno del 202. Las 256 películas de frontera incluyen tres controles de una misma mano con codificación idéntica. Hay 254 archivos distintos por contenido. El lector retrospectivo perdió cuatro manos completas por geometría. En el control del 203 que se detuvo al 89,65 %, el 208 rechazó tanto el falso antiguo como su gemelo correcto. También rechazó los seis aciertos del grupo histórico de siete decisiones de cruce débil. El coste de abstenerse es sustancial. [Relectura individual del par](Repeticion203.json).

## Fecha física y demora de confirmación

En cada una de [64 manos nuevas](frontera/README.md) se mantuvo la escena y se generó una recuperación completa junto a tres detenciones al 85, 88,5 y 89,8 %. Se comparan todos los cuadros disponibles hasta el plazo indicado. A 30 fps, tomar hasta el instante exacto y esperar el primer fotograma posterior son operaciones distintas.

| Demora tras T90 | Algún píxel diferente frente a los tres controles | Cambio sostenido en ≥64 píxeles frente a los tres | El modelo 200 da al cruce la puntuación mayor |
|---|---:|---:|---:|
| 0 s | 22 | 0 | 1 |
| 0,125 s | 54 | 41 | 10 |
| 0,25 s | 56 | 50 | 25 |
| 0,50 s | 62 | 56 | 38 |
| 1 s | 62 | 59 | 47 |
| 2 s | 63 | 63 | 55 |
| Final | 64 | 63 | 60 |

En el instante del T90, 42 de 64 recuperaciones eran idénticas hasta el último píxel a su control detenido al 89,8 %. Un detector determinista que solo reciba esas imágenes no puede distinguirlas sin equivocarse en un miembro del par. Es una cota de información en este simulador. El [modelo temporal 200](Cierres.json) utiliza un registro distinto del retrospectivo y obtuvo los 256 perfiles. Su comparación relativa entre cuatro trayectorias utiliza el instante verdadero para la auditoría. Con su regla individual histórica solo emitió 4 cifras de 64, las cuatro correctas. Se comprobó que las salidas hasta cada prefijo idéntico coincidían y que sustituir el futuro del atlas en cinco cortes no alteraba las probabilidades ya calculadas. El control final de seguimiento sigue usando todo el video.

### ¿El cambio de color viene del tejido o del archivo?

Tras la [segunda consulta](ConsultaHuella.md) y la [revisión de Gemini Neon](NeonHuella.md), volvimos a generar 128 videos del cruce libre y su control al 89,8 %. Se verificó que cada MP4 coincidiera byte por byte con el original. Se registraron tres etapas en la misma ejecución. La primera conserva el índice de 16 bits de la tabla de respuesta y evita el redondeo de salida a 8 bits. La última incluye la conversión de color y la codificación y decodificación del video.

| Etapa | Alguna diferencia en el T90 | Alguna diferencia a +0,5 s | Cambio sostenido a +0,5 s |
|---|---:|---:|---:|
| Antes del redondeo de salida | 48 / 64 | 64 / 64 | 9 / 64 |
| RGB de 8 bits | 48 / 64 | 64 / 64 | 18 / 64 |
| MP4 decodificado | 22 / 64 | 62 / 64 | 56 / 64 |

El criterio exploratorio exige tres cuadros seguidos con al menos 64 píxeles de toda la imagen cuya diferencia entre rojo y verde cambie dos niveles o más. No exige que sean las mismas posiciones. La cadena de video puede borrar la primera discrepancia y después extender cambios a más píxeles. No se puede atribuir por separado el efecto a un componente del códec. Estos recuentos dependen de conocer el gemelo de cada toma y no miden sensibilidad en pacientes. [Datos del experimento](Cuantizacion.json) · [Primeras diferencias](Huella.json).

## Decisión y siguiente prueba

Conservar el 202 como comparador experimental y la vía lenta del 208 como hipótesis. La próxima prueba debería separar la probabilidad de que haya cruce de la precisión de su fecha. Compararía una confirmación secuencial de duración variable con una fija, siempre en manos nuevas, y repetiría la misma escena en diferentes codificaciones. El selector debe basarse en lo visible sin recibir la duración verdadera. Se debe medir por separado si rescata casos de menos de 3 s y si conserva aciertos de 6 a 8 s. La reserva 2.1.5 se mantuvo fuera del proceso.

La [relectura de 110 MP4](Relectura.json) reprodujo las decisiones de seis lectores con una discrepancia temporal máxima inferior a 0,000001 s. Cuatro NVIDIA L4 realizaron 25.600 pasos. El [registro de Google Cloud](nube/Nube.json) estima 0,43 USD incluida la espera y 24,31 USD acumulados frente a 100 USD de límite. Es una estimación de cómputo, sujeta a la facturación efectiva. Se comprobó la retirada de recursos y la restauración de permisos y servicios.

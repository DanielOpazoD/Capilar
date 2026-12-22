# Capilar 276–280 · ¿Reconocemos el final o solo que hubo recuperación?

[Explorar el panel sin conexión](Panel.html) · [Tabla por video](Tomas.csv) · [Mediciones adicionales](Adicionales.csv) · [Repetir las pruebas](Reproducir.md)

**Se mantiene Capilar 244 como referencia de investigación.** La versión 280 añadió dos cifras en 672 rellenos lentos. Acertó una y la otra se adelantó 0,685 s. Cumplió la condición de seguridad frente a nuevos falsos positivos, pero perdió precisión en la confirmación. La vía de estudio del iPhone incorpora la referencia externa. El reloj que usa la aplicación no se sustituyó.

## Resultado del examen 281

Se conservaron las 2.304 películas simuladas de 288 manos, incluidas las 15 sin perfil. El [protocolo](Protocolo.md) separa 1.920 películas del examen principal y 384 de confirmación. Se fijó la [regla](Decision.md) con su [sello](Sello.json) antes de calcular estas métricas. La reserva 2.1.5 quedó fuera. Una mano puede aportar varios videos.

| Recuperaciones simuladas | Versión | Con cifra | Cobertura | Aciertos | Precisión | Error absoluto medio |
|---|---:|---:|---:|---:|---:|---:|
| Examen, todas | 244 | 220/864 | 25,46 % | 209 | 95,00 % | 0,1856 s |
| Examen, todas | 280 | 221/864 | 25,58 % | 210 | 95,02 % | 0,1858 s |
| Examen, lentas | 244 | 114/480 | 23,75 % | 107 | 93,86 % | 0,1860 s |
| Examen, lentas | 280 | 115/480 | 23,96 % | 108 | 93,91 % | 0,1863 s |
| Confirmación, lentas | 244 | 26/192 | 13,54 % | 23 | 88,46 % | 0,1869 s |
| Confirmación, lentas | 280 | 27/192 | 14,06 % | 23 | 85,19 % | 0,2053 s |
| Lentas en ambos bancos | 244 | 140/672 | 20,83 % | 130 | 92,86 % | 0,1862 s |
| Lentas en ambos bancos | 280 | 142/672 | 21,13 % | 131 | 92,25 % | 0,1899 s |

El T90 representa el 90 % de la recuperación del color del pulpejo desde el inicio de la retirada. Lento significa de 6 a menos de 8 s. La precisión es la proporción de cifras válidas con error absoluto menor de 0,5 s. La cobertura usa como denominador todas las recuperaciones. **De cada 100 recuperaciones lentas simuladas, unas 19 recibieron una cifra acertada.** Hay 11 tiempos errados entre 142 cifras, incluido uno con error de al menos 1 s. La abstención no significa que el relleno esté prolongado.

Un falso positivo es dar una cifra en un control o tomar la decisión antes de que ocurra el cruce programado. El lector decide retrospectivamente a los 9,9 s desde la retirada estimada. Puede reconocer que hubo cruce y asignarle un tiempo equivocado. Las cifras desde 8 s se comunican como ≥8 s. Hubo cero falsos positivos en ambos bancos, con 1.056 y 192 controles respectivamente. El resultado no garantiza riesgo cero en grabaciones futuras.

| Comparación | Aciertos lentos / cifras en bancos nuevos | Error medio lento | Aciertos / cifras válidas en archivo | FP en archivo |
|---|---:|---:|---:|---:|
| 244 | 130/140 | 0,1862 s | 2.900/3.127 | 5 |
| 256 | 131/142 | 0,1896 s | 2.925/3.155 | 5 |
| 274 | 132/144 | 0,1932 s | 2.931/3.172 | 7 |
| 280 | 131/142 | 0,1899 s | 2.923/3.155 | 5 |

El archivo de 29.376 películas en 41 series se usa para comprobar regresiones. 280 conservó las cinco falsas alarmas de 244 y evitó las dos adicionales de 274. En los dos casos del panel también rechazó la recuperación emparejada. La regla de 280 preserva las cifras de 244 y solo permite ampliaciones que 256 ya admitía. En los bancos nuevos acabó con las mismas admisiones que 256. La ganancia de cobertura frente a 244 no se puede atribuir a la nueva red. El examen sumó un acierto en una sola mano y la confirmación en ninguna. Los [resultados por versión](Resultado.json) incluyen 30.000 reponderaciones por mano y familia. Los intervalos describen la variación interna de estos bancos.

## Qué falló

En el [panel](Panel.html) se pueden alternar las capas de color y recorrer 640 parejas. Los botones de acierto y adelanto abren las dos mediciones añadidas. En cada pareja se simula la misma escena con recuperación y con detención. El lector evaluó las películas individualmente.

* **Pareja 97, con guante y escena limpia.** El lector midió 6,603 s para un T90 de 6,817 s. El error fue de 0,214 s.
* **Pareja 455, con guante y movimiento.** Midió 6,994 s para 7,679 s. La retirada estimada se adelantó 0,033 s. El final asignado cayó a 6,961 s de la retirada real, antes de que los píxeles de ambos videos se diferenciaran a los 7,200 s. En ese instante el color programado alcanzaba aproximadamente el 86,71 %, la reconstrucción óptica el 89,42 % y la neuronal el 90,44 %. Son interpolaciones entre muestras separadas por 0,25 s. Las dos reconstrucciones compartían un sesgo al alza. El modelo pudo usar imágenes posteriores para reconocer que sí hubo cruce.

El [análisis posterior del desfase](Desfase.json) incluye 135 mediciones lentas con pareja. En los 11 errores de al menos 0,5 s, reemplazar el inicio por el verdadero manteniendo el final estimado deja los 11 fuera de tolerancia. Ocho se adelantaron. El objetivo inmediato es mejorar la localización del final. Este análisis no se utilizó para modificar la regla.

De 530 abstenciones lentas, 418 quedaron sin el respaldo exigido de 256, 88 fuera del especialista lento y 24 con problemas de geometría o seguimiento. Son primeros motivos según el orden del programa. Retirar la exigencia de respaldo expondría también a controles. [Desglose](Contrastes.json) y [resultados por tramo, guantes y movimiento](Estratos.json).

## Qué aprendimos en cada ciclo

1. **276 · Aprender la diferencia entre cruzar y detenerse.** En cuatro GPU L4 de Google Cloud se entrenaron ocho redes. En selección, el contraste recuperó el 69,5 % de la diferencia de color entre trayectorias frente al 51,3 % inicial. Los controles con señal neuronal de cruce superior a 0,90 subieron de 7 a 14. El 87,2 % del error cuadrático de esta familia en las ventanas difíciles era común a ambos videos. [Entrenamiento y auditoría](nube/README.md).
2. **277 · Corregir la luz.** Se usaron 127 puntos del pulpejo y 23 testigos externos. Al introducir una deriva cromática común, el error del nivel final bajó de 15,20 a 3,54 puntos porcentuales en selección. Con una alteración localizada en el pulpejo todavía fue de 16,05 puntos. Sin perturbación añadida aumentó de 3,24 a 3,36. [Métodos y límites](Metodos.md).
3. **278 · Seguir la superficie.** En un [ensayo geométrico separado](superficie/README.md), la proyección curva acertó 34 veces en 48 recuperaciones frente a 2 de la plana. Ambas se abstuvieron en 48 controles. El ensayo conocía la geometría inicial y compartía supuestos con el generador. En los MP4 se usó una aproximación por normales. [Comparación de las capas](Separacion.json).
4. **279 · Confirmación retrospectiva.** Se compararon cruces, detenciones y recuperaciones posteriores. Los seis aciertos adicionales del desarrollo no se reprodujeron en las dos muestras nuevas. En el [estudio de visibilidad](banco/Visibilidad.md), 46 de 672 parejas del examen todavía compartían píxeles en el instante del T90. Que los píxeles cambien tampoco demuestra que el cambio proceda del pulpejo.
5. **280 · Captura directa.** Se incorporó al laboratorio iOS una entrada de fotodiodo con sincronización independiente. En cuatro cruces comparables del banco instrumental, la señal directa tuvo un error medio de 29 ms frente a 312 ms de H.264 a 12 Mb/s. Ambas vías cruzaron indebidamente en uno de cuatro controles detenidos. Es otra prueba y otro algoritmo de cruce. El fotodiodo se simuló y la prueba física con iPhone sigue pendiente. [Instrumentación](captura/README.md).

## Verificación y siguiente experimento

Se [releyeron 44 MP4](Relectura.json) desde el archivo, incluidos los cambios de admisión y los errores. Coincidieron las decisiones y la diferencia temporal máxima fue inferior a 0,000005 s. Se [auditaron 864 parejas](Auditoria.json). Se compiló iOS sin firma y se probaron las integraciones en el Mac. No se instaló en un dispositivo. La ronda costó aproximadamente USD 0,59 incluyendo espera, con USD 29,68 acumulados de USD 100. Se verificó el cierre de los recursos temporales. La factura y el uso efectivo de créditos pueden variar. [Revisión externa](Colaboracion.md).

La siguiente hipótesis es entrenar por separado el nivel medio y la diferencia entre ambas curvas. Conviene estimar qué intervalo de tiempos sigue siendo compatible con el color y probarlo en manos nuevas, junto con la captura directa calibrada. Los videos sintéticos prueban el comportamiento técnico bajo supuestos conocidos. Queda pendiente evaluar en personas con una referencia independiente. Sin validación clínica.

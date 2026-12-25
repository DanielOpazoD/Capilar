# Capilar 546–550 · ¿Dónde se recupera el color y cuándo se confirma?

[Comparar dos videos y ampliar el tramo del 85 al 92 %](Capilar550.html) · [Método y reproducción](Metodo550.md) · [Resultados completos](Resultados550.json) · [1.728 tomas](Tomas550.csv) · [Plan previo](Plan.md)

**Decisión.** Mantener 544 como base experimental. Conservar 550 como candidato de investigación. La nueva regla recuperó siete cifras correctas en cinco manos y mantuvo las 14 cifras previas intactas. El error medio de las emitidas aumentó 0,035 s en el primer examen, por encima del margen predefinido de 0,020 s. En la réplica bajó 0,034 s. No se cumplen todos los criterios para incorporarla a la aplicación.

## Resultados en videos cortos

Se evaluaron 192 manos sintéticas nuevas, con tres curvas y tres codificaciones por mano. El clip contiene de 1,7 a 2,2 s después de la retirada. La **cobertura útil** es la fracción de cruces visibles con una cifra sobre el dedo correcto y un error absoluto menor de 0,5 s. Todos los tiempos emitidos en estos bancos cumplieron ambas condiciones. El error medio absoluto (EMA) corresponde únicamente a las cifras emitidas, por lo que los grupos de comparación pueden diferir.

| Banco | Cruces visibles | 544 · 25 parches | 545 · Huella proyectada | 550 · Rescate espacial |
|---|---:|---:|---:|---:|
| Examen de 96 manos | 201 | 8 · 0,084 s | 8 · 0,131 s | 11 · 0,119 s |
| Réplica de 64 manos | 132 | 6 · 0,140 s | 12 · 0,147 s | 10 · 0,106 s |
| Total ordinario | 333 | 14 · 4,2 % | 20 · 6,0 % | **21 · 6,3 %** |
| EMA ordinario | | 0,108 s | 0,140 s | 0,113 s |
| Límite de 32 manos | 66 | 0 | 0 | 0 |
| Todos los bancos | 399 | 14 · 3,5 % | 20 · 5,0 % | **21 · 5,3 %** |

En los bancos ordinarios, 550 ganó 2,1 puntos porcentuales sobre 544. El aumento relativo del 50 % parte de una cobertura baja. La ganancia sobre 545 fue de una sola cifra y el EMA bajó 0,028 s. El error máximo de 550 fue 0,268 s. La incertidumbre de la ganancia frente a 544, remuestreando manos completas, abarcó de 0 a 8 aciertos en el examen y de 0 a 9 en la réplica. Ambos intervalos del 95 % incluyen la posibilidad de ningún beneficio.

* **Seguridad observada.** Los tres lectores emitieron cero cifras sobre 1.152 controles, 576 con detención antes de T90 y 576 sin blanqueamiento del objetivo. Hubo 243 controles nulos con un vecino activo. No hubo anticipos en 177 clips cuyo cruce llegaba después del corte, ni mediciones sobre tejido equivocado. Ningún lector emite una categoría de prolongación en este protocolo. Esto no establece un riesgo cero ni evalúa la capacidad de reconocer una prolongación verdadera.
* **Distribución.** De los 21 aciertos de 550, diez tuvieron operador con guante y once sin guante. Hubo diez en RGB, nueve en H.264 CRF 18 y dos en CRF 28. Las siete cifras adicionales pertenecen a cinco manos con T90 entre 1,10 y 1,37 s. Tres manos antes sin cifras aportaron al menos una. Ningún cruce de 1,7 s o más fue confirmado entre los 81 visibles de ese tramo. No se puede deducir rendimiento en rellenos de 6–8 s a partir de estas ventanas.
* **Por qué se abstiene.** Entre los 312 cruces ordinarios omitidos por 550, 225 no cumplieron las condiciones conjuntas de identidad, señal y estabilidad. Otros 87 quedaron bajo el corte final de confianza. Solo tres de esos 312 fallaron la comprobación geométrica simulada de la huella. La identidad material fina sigue siendo una incertidumbre.

## Qué añadió cada prueba

**Silueta y tejido.** En el examen, la intersección sobre unión entre la silueta estimada y la proyección verdadera del operador fue 94,7 %. Usar la silueta verdadera para aproximar la huella de la compresión solo obtuvo 71,3 %. La selección anatómica heredada de 545 obtuvo 85,9 %. En la réplica las cifras fueron 96,3 %, 75,7 % y 86,8 %. El índice temprano de blanqueamiento separó en promedio una respuesta y su control nulo (0,528 y 0,136 en el examen). Sus medias fueron idénticas entre las curvas que se detendrían y las completas. El mapa inicial identifica el comienzo, con poca información sobre el desenlace.

**Canales.** En promedio, el examen conservó 114,0 posiciones con los tres canales y 114,4 al exigir solo azul y verde. En la réplica fueron 117,6 con ambos criterios. Estos bancos apenas ponen a prueba el recorte selectivo del rojo. No se atribuye el aumento de aciertos al tratamiento del rojo. Se necesitan pares con saturación local controlada y grabaciones reales independientes.

**Qué información aporta el orden espacial.** Se forzó a cada red a dar un tiempo en las mismas tomas con T90 visible y soporte geométrico admisible, incluso si se habría abstenido. Son tiempos de diagnóstico. Se compara el error absoluto medio en segundos.

| Banco | Curvas | Promedio sin posiciones | Posiciones permutadas | Mapa sin derivadas explícitas | Mapa con dinámica |
|---|---:|---:|---:|---:|---:|
| Examen | 198 | 0,223 | 0,258 | 0,237 | 0,225 |
| Réplica | 132 | 0,201 | 0,230 | 0,207 | 0,209 |
| Límite | 60 | 0,193 | 0,282 | 0,209 | 0,191 |

Mantener posiciones fue mejor que mezclarlas en el examen. La diferencia de EMA en la réplica fue −0,021 s con intervalo de −0,060 a +0,017 s. Frente al promedio simple no hubo una ventaja clara en ningún banco. La dinámica ordenó por encima de su control a la curva que alcanzaba T90 en el 90,7 %, 92,8 % y 80,0 % de los pares analizables, contabilizando empates a medias. En la prueba de dirección se acertó el signo esperado en 17 de 31 manos analizables, frente al 48,8 % al mezclar posiciones. Este último diagnóstico usa el cambio visible completo de cada zona y no alimenta el reloj.

**Estimar un tiempo y confirmar el cruce son tareas diferentes.** En el desafío cercano al límite, el reloj dinámico forzado quedó dentro de medio segundo en 57 de 60 casos con cruce y geometría verificable. El lector con todas sus comprobaciones no emitió ninguna cifra entre los 66 cruces. Sustituir esas comprobaciones por una puntuación de cruce de al menos 0,5 en la rama dinámica habría producido 22 falsos positivos y seis anticipos en ese desafío. En los tres paneles juntos habría producido 100 y 32 respectivamente. [Análisis de sensibilidad](Sensibilidad550.json)

## Un límite concreto de la imagen

En los 22 pares del desafío que alcanzaban el T90 dentro del video se compararon los píxeles del núcleo simulado a igual tiempo. En RGB sin pérdida la mediana del cambio absoluto entre las dos versiones al cruzar fue apenas 0,132 niveles de 255 por canal. En CRF 18 la diferencia fue 0,414 niveles, mientras que el cambio entre cada positivo y su propia versión sin pérdida fue 1,778 niveles. Son dos comparaciones distintas y la alteración del códec puede estar correlacionada entre imágenes.

En CRF 28, **12 de 22 pares tuvieron píxeles idénticos en el núcleo desde la retirada hasta el cruce incluido**. En esos doce, la primera diferencia llegó en el fotograma siguiente en siete pares, en el segundo en tres, en el tercero en uno y en el cuarto en uno. Eso equivale a 0,033–0,133 s a 30 fps. Se comparó el núcleo, no todo el fotograma. Una sola diferencia de un píxel ya cuenta y por sí sola no confirma recuperación. [Contraste por códec](Contraste550.json) · [Serie hasta la primera diferencia](Demora550.json)

**Próximo experimento.** Conservar el reloj temporal sencillo y usar la distribución espacial como verificación independiente. En manos nuevas, guardar el instante candidato y volver a evaluar el mismo tejido 0,13, 0,27 y 0,50 s después, registrando por separado el tiempo de cruce y el retraso de confirmación. Comparar la captura directa con versiones comprimidas de esa misma toma. Priorizar cruces tardíos con poco margen y detener la emisión si no se puede distinguir un falso final.

## Alcance y trazabilidad

La revisión independiente de Fable 5.2 Extra motivó el control casi simétrico alrededor del 90 %, la verificación por canal y el análisis del riesgo de aprender la duración del video. El estudio utiliza una familia de simuladores compartida entre desarrollo y evaluación. No valida el desempeño en personas, en un teléfono ni frente a un observador humano.

Se entrenaron 16 redes en cuatro tareas con NVIDIA L4, con 19.200 pasos y 1.228.800 presentaciones de ejemplos. Las matrices sintéticas de desarrollo provienen de 216 manos para entrenamiento y 24 para elegir época. Se usaron otras 24 previas para las máscaras y 224 históricas para la calibración de la decisión. Costo estimado de cómputo de esta ronda con espera, USD 0,142. No es una factura. Se verificó la retirada de los recursos temporales y la restauración de servicios y permisos. [Ejecución](nube/Nube.json) · [Restauración](nube/Restauracion.json) · [Corte congelado](Ajuste550.json) · [Sello](Sello550.json)

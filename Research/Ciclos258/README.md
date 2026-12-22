# Capilar 258–262 · Qué cambia cuando se mueve el dedo

[Panel interactivo](Panel.html) · [Resultados por video](Tomas.csv) · [Protocolo](Protocolo.md) · [Reproducción](Reproducir.md)

**Se conserva el 244 como referencia de investigación. El 262 añadió cinco cifras en 672 rellenos lentos, con cuatro aciertos. Añadió un falso positivo en el archivo histórico.** Se estudia el T90 del color del pulpejo desde que el operador empieza a retirar el dedo. La decisión se toma tras 9,9 s de observación desde el inicio estimado. Las estimaciones admitidas desde 8 s se comunican como ≥8 s. Una abstención no permite inferir que el relleno esté prolongado.

## Recuperaciones de 6 a menos de 8 segundos

| Prueba | Versión | Cifras | Cobertura | Aciertos | Precisión | MAE | Errores ≥1 s |
|---|---:|---:|---:|---:|---:|---:|---:|
| Examen | 244 | 91/480 | 18,96 % | 86 | 94,51 % | 0,1947 s | 0 |
| Examen | 256 | 93/480 | 19,38 % | 87 | 93,55 % | 0,1963 s | 0 |
| Examen | 262 | 96/480 | 20,00 % | 90 | 93,75 % | 0,1958 s | 0 |
| Confirmación | 244 | 40/192 | 20,83 % | 37 | 92,50 % | 0,1973 s | 0 |
| Confirmación | 256 | 40/192 | 20,83 % | 37 | 92,50 % | 0,1969 s | 0 |
| Confirmación | 262 | 40/192 | 20,83 % | 37 | 92,50 % | 0,1970 s | 0 |
| Ambos | 244 | 131/672 | 19,49 % | 123 | 93,89 % | 0,1955 s | 0 |
| Ambos | 256 | 133/672 | 19,79 % | 124 | 93,23 % | 0,1965 s | 0 |
| Ambos | 262 | 136/672 | 20,24 % | 127 | 93,38 % | 0,1962 s | 0 |

Acierto significa error absoluto inferior a 0,50 s respecto al T90 programado. La precisión es la proporción de aciertos entre las cifras válidas. La cobertura usa todas las recuperaciones del grupo, aunque se haya perdido el seguimiento. El MAE es el error absoluto medio de las cifras válidas. Los resultados agrupados no sustituyen los dos criterios de aceptación separados.

* **Examen.** 5 cifras válidas adicionales con 4 aciertos y 0 cifras válidas retiradas con 0 aciertos. En 91 cifras válidas comunes el MAE pasó de 0,19466 a 0,19230 s. Cambio de cobertura de 0,35 a 2,07 puntos porcentuales y de MAE de -0,0084 a 0,0144 s.
* **Confirmación.** 0 cifras válidas adicionales con 0 aciertos y 0 cifras válidas retiradas con 0 aciertos. En 40 cifras válidas comunes el MAE pasó de 0,19729 a 0,19699 s. Cambio de cobertura de 0,00 a 0,00 puntos porcentuales y de MAE de -0,0061 a 0,0050 s.
* **Ambos.** 5 cifras válidas adicionales con 4 aciertos y 0 cifras válidas retiradas con 0 aciertos. En 131 cifras válidas comunes el MAE pasó de 0,19546 a 0,19373 s.

Intervalos centrales del 95 % al reponderar 30.000 veces manos completas dentro de cada grupo del simulador. Se compara 262 menos 244. Las películas de una misma mano están correlacionadas. Los intervalos no incorporan la incertidumbre sobre el realismo del simulador.

**Criterios incumplidos en el examen y de seguridad global** — mantener o mejorar la precisión, no elevar el MAE, cero falsos positivos en ambos estudios, evitar nuevos falsos positivos por identidad. **En los rellenos lentos de confirmación** — aumentar la cobertura, aumentar los aciertos.

## Seguridad y cobertura global

| Banco | Positivos | Controles | Cifras 244 → 262 | Aciertos 244 → 262 | FP 244 | FP 256 | FP 262 | Nuevos frente a 244 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Examen | 864 | 1056 | 191 → 196 | 179 → 183 | 1 | 1 | 1 | 0 |
| Confirmación | 192 | 192 | 40 → 40 | 37 → 37 | 0 | 0 | 0 | 0 |
| Archivo | 9920 | 12544 | 2393 → 2422 | 2222 → 2243 | 4 | 4 | 5 | 1 |

Se cuenta como falso positivo toda cifra en un control o antes del cruce programado. La comparación conserva las claves de cada error. Cero observados no equivale a riesgo nulo. Las 22.464 películas históricas se usaron para la comprobación de regresiones. La reserva 2.1.5 no intervino.

En el examen hubo un falso positivo compartido por los tres lectores. Era un control con giro, guante, tres dedos visibles y una perturbación óptica tardía. Los tres habrían mostrado ≥8 s. La puntuación de cruce de la red 258 fue de 0,844 y la de meseta fue de 0,013. El veto exigía más señales en contra y dejó pasar la decisión antigua. No puede deducirse cuál de las condiciones causó el error. En la confirmación no hubo falsos positivos.

De las 480 recuperaciones lentas del examen, las 480 llegaron a tener un perfil. La mayor pérdida de cobertura del 262 se produjo después. Se registraron 200 casos de cruce incierto, 76 de margen verde/rojo insuficiente, 56 fuera del especialista, 19 de posible detención, 19 refutados, 8 de seguimiento insuficiente y 6 por geometría. Son los primeros motivos aplicables. En el examen completo faltó el perfil en 11 videos de dos manos con guante que permanecieron en los denominadores.

## Por qué falló el control histórico

El nuevo falso positivo del archivo 215 fue una detención suave. En su pareja el simulador alcanzó el 90 % a los 7,636 s. El primer píxel diferente apareció a los 7,40 s y el control alcanzó como máximo el 89,42 % en las ventanas de referencia. La retirada se identificó correctamente en ambos. El lector dio 7,798 s a la recuperación y 7,644 s al control. Los dos márgenes regionales corregidos fueron positivos en ambos videos. La puntuación de cruce de 261 fue 0,952 y 0,950. La coherencia espacial comparte referencias y errores. [Caso reproducible](Gemelo.json)

## Comprobación exploratoria del acuerdo

Se conservó el tiempo de 262 solo cuando también 256 emitió una cifra. Esta comparación se definió tras detectar la regresión histórica. Los falsos positivos se cuentan en todo el banco. Las demás columnas corresponden a las recuperaciones de 6 a menos de 8 s.

| Prueba | Cifras | Aciertos | Precisión | MAE | FP nuevos frente a 244 |
|---|---:|---:|---:|---:|---:|
| Examen | 93/480 | 88 | 94,62 % | 0,1942 s | 0 |
| Confirmación | 40/192 | 37 | 92,50 % | 0,1970 s | 0 |
| Archivo | 1201/5660 | 1113 | 92,67 % | 0,2105 s | 0 |

El acuerdo retuvo dos de las cinco nuevas cifras en los 672 rellenos lentos y acertó ambas. Se descartó el falso positivo adicional del archivo. En los 5.660 lentos del archivo la precisión entre las cifras cayó levemente, de 92,76 % a 92,67 %. En la confirmación no hubo ninguna cifra adicional. La intersección tampoco impide que ambos motores se equivoquen juntos. Ningún resultado de este anexo permite promover un modelo en esta ronda. [Diseño](Acuerdo.md) · [Resultados del acuerdo](Acuerdo.json)

## ¿El movimiento altera la fecha aunque no cambie la recuperación?

Cada mano del reto tiene cuatro versiones con el mismo T90 y otras cuatro con detención. Esta tabla usa las recuperaciones con perfiles disponibles en las cuatro condiciones. Compara **dos relojes internos**, incluso si el lector final se abstiene. No son cifras entregadas al usuario. La variación absoluta es el promedio de las diferencias absolutas al añadir movimiento manteniendo fija la iluminación. El sesgo conserva el signo. Las tres columnas de tiempo están en segundos.

| Grupo y manos | Reloj | Variación absoluta | Sesgo | MAE | Aciertos | Errores ≥1 s |
|---|---|---:|---:|---:|---:|---:|
| Examen · 96/96 | Base | 0,429 | -0,286 | 0,464 | 257/384 | 42 |
| Examen · 96/96 | Pareado | 0,344 | -0,195 | 0,425 | 274/384 | 32 |
| Confirmación · 48/48 | Base | 0,409 | -0,212 | 0,459 | 128/192 | 20 |
| Confirmación · 48/48 | Pareado | 0,339 | -0,137 | 0,432 | 129/192 | 13 |

* **Examen.** El cambio en la variación absoluta fue de -0,085 s (intervalo de -0,106 a -0,065). El cambio en MAE fue de -0,039 s (de -0,055 a -0,024).
* **Confirmación.** El cambio en la variación absoluta fue de -0,070 s (intervalo de -0,110 a -0,035). El cambio en MAE fue de -0,027 s (de -0,053 a -0,003).

Se usaron 20.000 reponderaciones de las manos completas para estos contrastes exploratorios. La intervención mueve la imagen y vuelve a codificarla y a seguirla. No modela todo el movimiento 3D del dedo. [Pares de relojes](Movimiento.csv) · [Diseño físico](banco/Movimiento.md)

**El efecto de la selección.** En el conjunto de las 192 recuperaciones de confirmación, el reloj pareado redujo el MAE de 0,459 a 0,432 s. Al limitar la comparación a las 40 admitidas por 244, ese mismo cambio lo elevó de 0,197 a 0,215 s. El lector final usa una corrección regional más pequeña en las admisiones antiguas. Evaluar solo el reloj interno habría ocultado esa diferencia.

**Cuánta información aporta el color.** Medio segundo después del T90, en las parejas con una detención entre el 89 y menos del 90 %, el desenlace por sí solo explicó el 4,5 % de la variación de la mediana de verde menos rojo de 127 puntos en el reto y el 4,3 % en confirmación. El movimiento junto con sus interacciones explicó el 53,6 % y el 51,2 %. Es una descomposición de la variación en 28 y 14 manos, respectivamente. No son tasas de acierto. [Resultados ópticos](banco/Movimiento.json)

## Las cinco intervenciones

1. **258.** Cuatro GPU L4 entrenaron ocho redes. En selección, la combinación de consistencia temporal y atención regional redujo los controles con puntuación de cruce superior a 0,90 de ocho a tres. Los aciertos con puntuación alta pasaron de 216 a 177. Estos son resultados de las redes aisladas. Sus decisiones no sustituyen al lector. [Pruebas por rama](nube/Transiciones.json)
2. **259.** Se reconstruyó la señal del centro y la periferia por separado. En 96 manos de selección la raíz del cambio cuadrático medio del verde tardío atribuible al movimiento cayó de 0,167 a 0,123 en el centro y de 0,165 a 0,100 en el anillo. Unidades de la representación. [Contrastes](Regiones259.json)
3. **260.** Se estimó el componente óptico del movimiento manteniendo la ganancia de la diferencia media entre desenlaces. La proyección aislada redujo la variación de color pero empeoró el sesgo del cruce aparente en los 104 pares comparables. En la periferia la corrección regional sí redujo el adelanto aparente de 0,608 a 0,126 s en 171 de 758 pares. Es un diagnóstico del contraste visible, condicionado a observar ambos cruces. [T50 y T90 aparentes](Cruces260.json)
4. **261.** Se calificaron por separado el cruce y el riesgo de errar el tiempo. Incluso una decisión positiva previa puede ser refutada. En desarrollo, el margen y el acuerdo de ambas zonas dejaron 10 cifras adicionales de 9 manos, con 10 aciertos. La selección de la regla usó esas campañas. [Sensibilidad y exclusión de campañas](Desarrollo262.json) · [Revisión de diseño](Colaboracion.md)
5. **262.** La captura del iPhone separa el contraste centro–anillo de la diferencia entre testigos de la falange. En 18 videos dorsales ya comprimidos el error incremental medio de cambio de color fue 0,00444 a 12 Mb/s y 0,00813 a 2 Mb/s objetivo, en unidades logarítmicas. Falta la referencia real anterior a la primera compresión. Se compiló para iOS sin firma ni instalación. [Mediciones y limitaciones](captura/README.md)

## Ensayo complementario de seguimiento

Al permitir que un cuadro reciente restaure el enlace con el inicial, se recuperaron 954 de 954 ventanas en las 18 grabaciones de desarrollo. La ganancia de una modulación artificial de verde fue 1,005. Este ensayo mide sensibilidad a una perturbación conocida, sin referencia anatómica real. En la simulación con oclusión siguieron perdiéndose 670 cuadros visibles. El método quedó fuera del lector sellado y de la aplicación. [Controles y límites](continuidad/README.md)

## Prioridades para los próximos cinco ciclos

* **264.** Evaluar el acuerdo de 256 y 262 con datos nuevos. Fijar la regla antes de simular y conservar el 244 como comparador. La ganancia observada de dos aciertos puede no repetirse.
* **265.** Entrenar con más pares que solo se separen al final, incluidos controles con cambio óptico tardío. Medir dónde aparece la primera diferencia visible y si llega antes de la decisión de 9,9 s.
* **266.** Estimar cuánto del cambio de color pueden explicar las referencias compartidas por centro y anillo. Comprobar si una referencia óptica separada refuta el cruce cuando una luz en movimiento engaña a ambas zonas.
* **267.** Probar el enlace corto en nuevas manos con varios dedos y reaparición tras oclusión. Exigir una medida independiente de la posición para distinguir continuidad de identidad anatómica.
* **268.** Comparar en una misma toma del iPhone la señal directa y la codificada con marcas de tiempo emparejadas y una referencia externa. Separar el error de seguimiento, el de captura y el del reloj. La concordancia entre dos procesamientos de una imagen no basta para validar el T90 en personas.

## Verificación

La regla y los pesos se fijaron mediante [un sello de contenido](Sello.json). Se verificaron 45 videos por la ruta completa de MP4 frente al análisis por lotes. La diferencia máxima de tiempo fue 0,0000002 s. Se incluyen los [cambios de decisión](Auditoria.json), [el análisis primario](Resultado.json) y el [estudio de los relojes internos](Relojes.json).

La estimación de cómputo de esta ronda es de 0,48 USD y el acumulado estimado es de 28,09 USD sobre un límite de 100 USD. Falta confirmar la factura y la aplicación de créditos. No se enviaron videos personales a la nube.

**Uso exclusivo de investigación.** Estos resultados no estiman precisión en pacientes y no demuestran superioridad frente al conteo humano.

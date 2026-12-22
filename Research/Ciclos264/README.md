# Capilar 264–268 · ¿Cuándo confiar en el final del relleno?

**Se conserva Capilar 244 como referencia de investigación.** El 268 añadió cuatro cifras correctas en 672 recuperaciones lentas nuevas. En el archivo histórico introdujo dos falsos positivos y en la confirmación aumentó ligeramente el error absoluto medio. El 264 conservó los falsos positivos de 244 y tampoco cumplió los objetivos de cobertura. Ninguno de los candidatos sustituye al lector de referencia. Estos resultados proceden de simulación y no constituyen validación clínica.

[Abrir el panel interactivo](Panel.html) · [Mediciones](Tomas.csv) · [Todas las admisiones adicionales](Adicionales.csv) · [Protocolo previo](Protocolo.md) · [Auditoría reproducible](Reproducir.md)

## Resultados

Se mide el T90 programado del pulpejo desde que el operador empieza a retirarse. El lector decide a los 9,9 s del inicio estimado. Si acepta un tiempo de 8 s o más, lo comunica como ≥8 s. Ante insuficiencia de evidencia se abstiene. Las comparaciones usan los tiempos internos.

| Rellenos de 6 a menos de 8 s | Lector | Cifras válidas | Cobertura | Aciertos <0,50 s | Precisión entre cifras | Error absoluto medio |
|---|---:|---:|---:|---:|---:|---:|
| Examen | 244 | 117/480 | 24,38 % | 106 | 90,60 % | 0,2113 s |
| Examen | 264 | 117/480 | 24,38 % | 106 | 90,60 % | 0,2086 s |
| Examen | 268 | 120/480 | 25,00 % | 109 | 90,83 % | 0,2075 s |
| Confirmación | 244 | 36/192 | 18,75 % | 35 | 97,22 % | 0,1622 s |
| Confirmación | 264 | 36/192 | 18,75 % | 35 | 97,22 % | 0,1630 s |
| Confirmación | 268 | 37/192 | 19,27 % | 36 | 97,30 % | 0,1650 s |
| Conjunto descriptivo | 244 | 153/672 | 22,77 % | 141 | 92,16 % | 0,1998 s |
| Conjunto descriptivo | 264 | 153/672 | 22,77 % | 141 | 92,16 % | 0,1979 s |
| Conjunto descriptivo | 268 | 157/672 | 23,36 % | 145 | 92,36 % | 0,1975 s |

Las cuatro admisiones ganadas corresponden a cuatro manos. Las cifras comunes no cambiaron de lado del límite de 0,50 s. El 268 acertó en **145 de las 672 recuperaciones ofrecidas (21,58 %)**. En otras 12 dio una cifra con error ≥0,50 s y en 515 se abstuvo. Entre las de 7,5 a menos de 8 s hubo 33 aciertos de 37 cifras en 174 casos. No se alcanzó la meta de cobertura generalizable.

Se estimó la variabilidad mediante 30.000 reponderaciones de manos dentro de los grupos. En el examen el intervalo central del 95 % del cambio de cobertura fue de +0,13 a +1,46 puntos porcentuales. El cambio de error medio fue de −0,0038 s, con intervalo de −0,0115 a +0,0041 s. En confirmación fue de +0,0028 s, con intervalo de −0,0058 a +0,0111 s. Las variaciones de error admiten ambos signos. Estas bandas son condicionales a las manos observadas. El protocolo exigía satisfacer cada banco por separado.

| Todas las duraciones | Recuperaciones | Controles | Cifras 244 → 268 | Aciertos 244 → 268 | FP 244 | FP 264 | FP 268 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Examen | 864 | 1.056 | 226 → 229 | 207 → 210 | 0 | 0 | 0 |
| Confirmación | 192 | 192 | 36 → 37 | 35 → 36 | 0 | 0 | 0 |
| Archivo histórico | 10.976 | 13.792 | 2.624 → 2.676 | 2.438 → 2.474 | 5 | 5 | 7 |

Una cifra en un control o una decisión anterior al cruce es un falso positivo (FP). Cero observaciones en 1.248 controles nuevos es compatible con riesgo residual. Las películas se agrupan en 288 manos. Por ejemplo, con cero manos afectadas de 240 en el examen, el límite binomial superior unilateral del 95 % es 1,24 % por mano bajo independencia e igual probabilidad de fallo por mano. Las familias de simulación están relacionadas. En el archivo, de las 52 cifras válidas ganadas solo 37 acertaron. Los errores de al menos un segundo aumentaron de 9 a 12. El archivo comprueba regresiones y no se usó para ajustar los criterios.

## Por qué sigue fallando

1. **Seguridad y error común.** La mano 11300102 del archivo 215 tenía una recuperación de 7,636 s y una detención en el 89,42 %. En dos versiones de la detención, con y sin perturbación cromática, el 268 informó 7,44 y 7,63 s. Las cuatro zonas tenían poca dispersión, pero la recuperación estimada en el último segundo era 98,64 % y 98,81 %. El verificador tardío daba 97,80 % y 98,37 % de apoyo al cruce. El origen de retirada coincidía con el programado. Es un fallo en la estimación del final. El 262 ya equivocaba la versión sin perturbación. El 264 rechazó ambas. [Reconstrucción de las cuatro trayectorias](Caso215.json).
2. **Cobertura.** De 515 abstenciones lentas, 420 no obtuvieron respaldo de los lectores previos, 48 quedaron fuera de la franja del especialista y 23 recibieron un veto previo. Las demás corresponden a geometría, registro, seguimiento o falta de segunda confirmación. Es la primera condición fallida, no una atribución causal exclusiva. Hubo perfiles para 474 de las 480 recuperaciones lentas del examen. Extraer un perfil fue mucho más frecuente que medir su final con suficiente confianza.
3. **Compresión.** En dos parejas el MP4 completo fue idéntico pese a tener desenlaces distintos. Ningún lector determinista que reciba únicamente esos bytes puede separar los desenlaces. En las mismas cuatro películas recodificadas con CRF 14 reaparecieron diferencias antes del cruce. Al volver a pasar por el lector 268 las cuatro quedaron sin cifra. Se mantuvieron los originales en el análisis. [Comprobación del lector](Codificacion.json) y [estudio del codificador](banco/Visibilidad.md).
4. **Luz y movimiento.** En 32 manos del reto con detención próxima al 90 %, medio segundo después del T90 de la pareja, el cruce aislado explicó un 6,2 % de la variación intramano del indicador verde menos rojo. La luz sola explicó el 44,3 % y el movimiento con sus interacciones el 47,5 %. La perturbación cromática sobre la detención imitó el signo de la recuperación durante dos ventanas en 71 de 88 manos evaluables y la igualó o superó en magnitud en 54. Son intervenciones deliberadas del simulador. No indican frecuencia clínica.

## Qué aportó cada ciclo

* **264.** Se reprodujo prospectivamente el acuerdo de 256 y 262, usando el tiempo de 262. En los nuevos bancos mantuvo las mismas admisiones lentas de 244. Los motores comparten datos y parte del proceso de medición.
* **265.** Se entrenaron ocho redes en cuatro GPU NVIDIA L4 con 25.600 pasos. Se compararon comienzos idénticos, perturbaciones de luz tardías y su combinación. En la selección, la mezcla óptica redujo los controles con puntaje alto de 9 a 5 y los aciertos altos de 182 a 168. El verificador se aplicó a las propuestas adicionales. [Comparación de las cuatro familias](nube/README.md).
* **266.** Cuatro grupos disjuntos de puntos del pulpejo y sus respectivas referencias ópticas estimaron el color residual. En las 96 manos lentas de selección, la razón entre variación por luz y separación de desenlaces bajó de 1,11–1,21 a 0,52–0,63. La razón análoga por movimiento pasó de 0,58–0,59 a 0,57–0,77. La correlación de los errores entre grupos fue de 0,81 a 0,93. Distintos puntos no equivalen a evidencias independientes. En 144 pares difíciles, el clasificador por parejas ordenó correctamente 133 y la mediana simple 135. [Medidas ópticas](Optica266.json) y [clasificación](Verificacion266.json).
* **267.** Se comparó el seguimiento directo con el enlace corto y dos anclas de textura. En 64 manos rígidas la doble comprobación acertó todos los cuadros visibles. Al añadir deformación, el enlace verificado conservó 3.677 de 6.288, sin aceptar sustituciones en 1.456 cuadros ocultos. Perdió las 32 reapariciones. En 18 videos dorsales aceptó 919 de 1.080 cuadros. El ensayo de identidad se mantiene separado de las decisiones de T90. [Seguimiento](continuidad/README.md).
* **268.** Se integraron la corroboración tardía, la dispersión del residuo y un reloj óptico para nuevas mediciones. [Regla elegida antes del examen](Seleccion.md). En paralelo, la app del iPhone incorporó una opción para comparar señal directa y H.264 con una referencia sincronizada. La prueba de Mac con dos secuencias sintéticas demostró que una referencia espacial desplazada puede aumentar el acuerdo interno a la vez que multiplica por 8,53 el error externo. Compilación sin firma y sin instalación. No se obtuvo una captura instrumental de iPhone. [Protocolo del dispositivo](captura/README.md) y [baliza para comprobar el reloj](captura/Baliza268.html).

## Verificación y siguiente decisión

El banco 269 fue el examen técnico de estos cinco ciclos. Se conservaron todos los denominadores. Hay 640 parejas lentas con control directo en el panel. Las otras 32 recuperaciones lentas también se incluyen en el resultado principal. [Resultados](Resultado.json) · [Cotejo por parejas](Contrastes.json) · [Cambios y controles](Auditoria.json) · [Verificación del banco](banco/README.md).

El modelo y las métricas se cerraron antes de puntuar en el commit 9182232. Las 49 relecturas desde MP4 coincidieron en admisión con el análisis por lotes. La mayor diferencia temporal fue de 0,000000212 s. La reserva 2.1.5 quedó fuera de entrenamiento, selección y evaluación. No se transfirieron videos personales a la nube. Coste estimado de esta ronda de 0,53 USD, acumulado estimado de 28,62 USD desde la 77 sobre el límite de 100 USD. La factura y la aplicación de créditos no se han confirmado. Se retiraron los recursos temporales y se comprobaron servicios y permisos. [Cómputo](nube/Nube.json) · [Colaboración externa](Colaboracion.md).

La próxima prueba debería medir el error que comparten las cuatro zonas ante una referencia externa conocida, con el mismo tejido grabado antes y después del codificador. Medir por separado la identidad tras deformación y oclusión. El caso 215 debe quedar como control de regresión. Cualquier regla nueva requerirá otras manos independientes para decidir si mejora.

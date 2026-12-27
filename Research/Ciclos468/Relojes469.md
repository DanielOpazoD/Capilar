# Capilar 469 · ¿Cuándo terminan las distintas zonas?

[Abrir el visor local](Relojes469.html) · [Resultados por grupo](Resultados469.json) · [Código del reloj](relojes469.py)

El reloj regional estima un T90 óptico auxiliar. La concordancia entre zonas ayuda a detectar fallos locales y también puede engañar. En la mano 03 del visor, las zonas concuerdan y la estimación se atrasa 0,74 s. En la mano 02 detenida al 89,5 %, el reloj encuentra un final aparente a los 2,66 s con RGB conservado. La prueba adicional de estabilidad lo descarta. Conviene conservar el reloj como evidencia complementaria.

## Cómo interpreta el video

1. Cada zona de la superficie estimada por 468 sigue el tejido en coordenadas de reposo. El reloj solo recibe esa superficie y sus curvas ópticas. El tiempo parte de la retirada del operador. El déficit se divide por el valor visible a los 0,5 s. Con 19 muestras cada 0,5 s, la ventana termina a los 9,5 s.
2. Para cada zona se exige amplitud inicial de al menos 2 unidades de contraste, diez observaciones útiles incluida la primera, y dos desde los 8,5 s. Los huecos de más de un segundo impiden interpolar el cruce. El suavizado local usa tres observaciones contiguas con pesos ¼, ½ y ¼.
3. Se busca el primer cruce del 10 % de déficit con dos observaciones al nivel o por debajo en un segundo. Se descarta si hay un repunte sostenido sobre el 16 %, mediana terminal mayor al 10 %, última observación excesiva o pendiente terminal positiva superior a 0,06 por segundo. El reloj requiere observación tardía aun si el cruce ocurrió pronto.
4. La recuperación que transcurrió hasta la primera muestra puede sesgar el tiempo. Una extrapolación lineal desde los 0,5–1,5 s permite anticipar la estimación hasta 0,5 s. La amplitud se corrige hasta un 30 %. Esta corrección se aplica únicamente cuando se observó el cruce original y se confirmó su persistencia.
5. La mediana ponderada combina al menos tres zonas favorables, con al menos el 55 % del peso válido y tamaño efectivo de Kish de 2,5 o mayor. Los pesos premian la calidad espacial y la amplitud y penalizan el ruido local. El tamaño efectivo limita la concentración de peso. Las zonas pueden compartir errores de iluminación y compresión.

La salida de `predict(surface)` distingue el tiempo antes de corregir (`visible`), el ajustado (`time`), el déficit terminal (`end`), el soporte temporal y espacial (`support`) y el semiancho entre percentiles ponderados 16 y 84 del tiempo (`spread`). El índice `score` combina soporte, acuerdo, concentración, dispersión y ruido. Carece de calibración probabilística. La marca `stable` requiere peso favorable ≥70 %, dispersión ≤0,60 s, percentil 80 del déficit terminal <10 %, puntuación ≥0,40 y extremo superior de sensibilidad disponible.

Los extremos `low` y `high` exploran perturbaciones del umbral por ruido local hasta cinco puntos porcentuales, variación entre zonas y media separación temporal de muestra. El extremo superior queda abierto si menos del 60 % del peso válido confirma también el umbral estricto. Esta banda de sensibilidad carece de cobertura estadística garantizada.

## Resultados históricos de desarrollo

Son 72 manos simuladas de 466. Cada mano produce tres calidades de imagen y tres trayectorias emparejadas. Los 648 videos incluyen 216 recuperaciones completas, 216 detenidas y 216 nulas. Son observaciones correlacionadas reutilizadas para desarrollo. Se comparan relojes individuales, antes de las reglas finales del lector. Se incluyen tiempos desde 8 s para auditar el comportamiento en ese límite.

| Reloj | Con tiempo / 216 completas | Aciertos <0,5 s | Error absoluto medio | Falsos finales / 216 detenidas | Falsos finales / 216 nulas |
|---|---:|---:|---:|---:|---:|
| Central de 463 | 117 | 48 | 0,792 s | 57 | 2 |
| Regional sin corregir amplitud | 68 | 35 | 0,615 s | 7 | 0 |
| Regional con corrección | 68 | 41 | 0,557 s | 7 | 0 |
| Regional con puntuación ≥0,40 | 16 | 15 | 0,312 s | 0 | 0 |
| Regional estable | 11 | 10 | 0,305 s | 0 | 0 |

En las 67 recuperaciones con tiempo tanto central como regional, el error absoluto medio bajó de 0,689 a 0,558 s. La corrección redujo el error medio absoluto en el conjunto regional, pero el sesgo medio pasó de +0,096 a −0,158 s. Siete de las 68 estimaciones quedaron al lado equivocado de los 8 s. De 35 bandas cerradas, 33 incluyeron la referencia, con ancho mediano de 2,99 s. Otras 33 bandas quedaron abiertas.

| Recuperación real del simulador | Con tiempo regional | Aciertos <0,5 s | Error absoluto medio | Estables |
|---|---:|---:|---:|---:|
| <6 s | 14/27 | 11 | 0,384 s | 7 |
| 6 a <7 s | 26/54 | 13 | 0,617 s | 2 |
| 7 a <8 s | 24/81 | 14 | 0,609 s | 2 |
| 8 a <10 s | 4/54 | 3 | 0,454 s | 0 |

La compresión es una limitación importante. De 72 recuperaciones por formato, hubo 43 tiempos con RGB conservado, 22 con H.264 CRF 18 y 3 con CRF 28. Las 11 estimaciones estables procedieron de RGB. Solo 4 se situaron en el tramo de interés de 6 a menos de 8 s. El reloj por sí solo pierde cobertura y conserva falsos finales si se usa sin restricciones. Falta contrastarlo en grabaciones reales con referencia independiente. Sin validación clínica.

## Reproducción

Se necesita el banco local histórico 466 con los archivos de 462 en `build/ciclos462/local462`, el entorno de investigación del proyecto y, para revisar el visor, Playwright con Chromium. El HTML generado se puede abrir sin instalar estas dependencias.

```sh
cd Research/Ciclos468
source ./entorno.sh
"$P" -B -m unittest pruebas469
"$P" -B mapas468.py map 466 desarrollo examen replica extra
"$P" -B evaluar469.py
"$P" -B visor469.py
node pruebasVisor469.cjs
```

El visor contiene ejemplos seleccionados de las mismas tres manos en 18 configuraciones. Su prueba recorre las celdas disponibles en dos anchos de pantalla y comprueba que la página funciona sin conexiones.

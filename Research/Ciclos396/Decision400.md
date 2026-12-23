# Decisión antes de conocer los resultados de 400

Se fija la [política](politica400.py) del conjunto de 16 redes conforme al [plan](Plan.md). Los cuatro brazos, la comparación sin verificación de lado independiente, sin revisión de calidad y sin corrección adicional del experto son diagnósticos. Las dos últimas variantes conservan las señales de entrenamiento. La comparación entre brazos cambia también el número de redes respecto del conjunto completo. Ninguna variante se elige mirando el examen.

Para llamar prolongada a una recuperación nueva se exige que el clasificador le asigne al menos 0,60, que la probabilidad de cruce sea al menos 0,90 y que la masa tardía del reloj sea al menos 0,80. La estimación de cruce ya ocurrido en la ventana de 8 s debe ser baja y en las dos últimas debe ser alta. Se contrasta con 394. Si ya había una categoría prolongada se comprueba con reglas propias. Una prolongación no recibe un tiempo puntual.

Se revisan los descartes de calidad con el apoyo de 13 zonas, el avance mínimo y el resto de condiciones de 394. La nueva estimación temporal da más peso al experto cuando la curva parece de dos velocidades. Si el soporte óptico es muy bajo y no se observa avance, se suspende esa lectura. Se permite otro rescate con respaldo alto de las dos redes y avance óptico. Los umbrales, ponderaciones e hipótesis se exploraron en desarrollo y no son límites fisiológicos.

## Aprendizajes del desarrollo

La primera política usó un umbral uniforme de 0,50 para mantener cifras y una mezcla fija del 55 % del reloj nuevo. En los 960 casos de 394 quedó en 46 aciertos y 7 falsas alarmas, una de ellas nueva. Se descartó. Una corrección lineal regularizada del tiempo con hasta 18 variables no mejoró de forma consistente la media del error en los dos bancos recientes. Se retuvo la combinación dependiente de la forma y se reforzó el requisito de avance para los rescates.

| Desarrollo | Cifras de 6 a <8 s | Aciertos | Error medio | ≥8 s correctos | Alarmas | Largos llamados cortos | Útiles totales |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8.744 intentos, 394 | 441 | 333 | 0,379 | 23 | 31 | 50 | 501 |
| 8.744 intentos, 400 | 421 | 312 | 0,367 | 26 | 25 | 31 | 477 |
| Banco 388, 394 | 34 | 25 | 0,425 | 5 | 2 | 2 | 46 |
| Banco 388, 400 | 31 | 22 | 0,404 | 6 | 0 | 1 | 43 |
| Banco 394, 394 | 59 | 50 | 0,347 | 0 | 7 | 12 | 50 |
| Banco 394, 400 | 59 | 51 | 0,256 | 3 | 6 | 9 | 54 |

Las dos últimas series están incluidas en el total. En desarrollo se pierden aciertos y cobertura respecto de 394 en el agregado. El resultado reciente depende en parte de retirar una lectura de 3,8 s para una recuperación de 7,6 s. Hay una falsa alarma y una subestimación de categoría en archivos donde 334R no cometió esos errores. El balance amerita una prueba de generalización independiente, sin asumir mejora ni sustituir la base. Ver [datos del desarrollo](Desarrollo400.json).

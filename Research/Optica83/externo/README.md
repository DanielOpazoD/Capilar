# Banco externo de perfiles de color

Este ensayo evalúa la primera emisión del reloj temporal de 83. No usa el generador de las rondas previas, el selector híbrido, videos ni bases de entrenamiento. El diseño independiente permite buscar atajos del modelo. No prueba localización anatómica, extracción de perfiles desde imágenes ni generalización a pacientes.

## Diseño

Se generan 96 escenas sintéticas, 32 por banda inicial de T90. El intervalo de la primera banda va de 1,40 a 2,90 s, el de la segunda de 3,00 a 5,90 s y el de la tercera de 6,00 a 8,10 s. Se repiten seis intervenciones por escena y se conserva en cada una la misma realización de ruido, geometría, pulso, pigmentación sintética y calidad de seguimiento. El archivo de entradas no contiene etiquetas ni la identidad de las parejas.

| Posición | Intervención | Referencia |
|---|---|---|
| 0 | Mezcla fija de luz cálida y fría | T90 inicial |
| 1 | Mezcla y potencia variables de ambas fuentes | Mismo T90 |
| 2 | Cambio de duración con iluminación fija | T90 inicial más 1,25 s |
| 3 | Tejido en reposo con brillo local y segundo destello | Sin cruce |
| 4 | Recuperación detenida con luz fija | Sin cruce |
| 5 | Misma detención con luz variable | Sin cruce |

Se incluyen 288 perfiles con cruce y 288 sin cruce, correspondientes a 96 escenas independientes. Cada perfil contiene una muestra de reposo seguida de 38 ventanas centradas cada 0,25 s de 0,50 a 9,75 s. Se modelan 13 zonas, anillo de referencia y falange. Los tres primeros canales contienen sRGB en escala de 0 a 255. El cuarto simula la confianza del seguimiento y se mantiene idéntico en las seis intervenciones.

El déficit latente sigue una función de coseno con soporte finito y exponente de forma aleatorio. El argumento se escala para que la primera llegada al 10 % del déficit inicial ocurra exactamente en la fecha asignada. Cada zona varía mediante una perturbación de la curva que preserva el promedio ponderado. Se comprueba numéricamente que el déficit de la suma del verde difuso lineal de las trece zonas coincide con el objetivo antes de luz, pulso, reflexión, saturación y respuesta de cámara. No se fija el objetivo sobre el verde sRGB ya procesado.

La atenuación relativa se aplica exponencialmente a tres bandas con distinta sensibilidad. Cada zona recibe una mezcla espacial de dos fuentes RGB lineales con pesos temporales de color e intensidad que no dependen del T90. Se agrega reflexión superficial, modulación pulsátil y ruido de magnitud dependiente de la señal. Después se recorta la señal, se aplica la transferencia sRGB, se cuantiza a ocho bits y se promedian ocho submuestras por ventana. Son hipótesis de simulación, no constantes ópticas medidas. El desplazamiento de 1,25 s cambia la escala temporal de la curva y conserva la retirada.

En los pares 0–4 y 1–5 se mantiene el mismo prefijo y se impide la continuación en una rama al llegar a un déficit de entre 11,5 y 19 %. La rama que continúa cruza el 90 %. La que se detiene nunca lo alcanza. Para verificar el prefijo solo se cuentan ventanas que cierran antes de la bifurcación o justo en ella. El control de igualdad es exacto en las cuatro componentes de las quince zonas. Se exige también que exista divergencia posterior.

## Lectura

- `total.sensitivity` es la fracción de cruces verdaderos con una emisión ya vencido el T90. `hitSensitivity` añade el requisito de error absoluto menor de 0,50 s. El error medio y la precisión se calculan entre emisiones válidas. Las señales nulas, las detenciones y los anuncios anteriores al cruce aportan falsos cuando reciben una cifra. Se distinguen las anticipaciones y los falsos sobre controles.
- `light` mide la variación de T90 al cambiar la luz. `shift` mide el cambio al desplazar la recuperación. Se espera un desplazamiento de 0 y de 1,25 s respectivamente. El criterio `within025` exige dos emisiones válidas y una desviación absoluta del cambio esperado de hasta 0,25 s. La fracción se da entre pares válidos y sobre todos los pares. Si ambas intervenciones producen abstención, no se considera un acierto. Dos estimaciones igualmente sesgadas pueden satisfacer la tolerancia de cambio. Por eso se informa también `bothAccurateAndWithin`.
- `continuation` agrega 192 pares relacionados. `isolatedHit` exige acertar en el perfil que continúa y abstenerse en el que se detiene. `anyAnnouncementInCommonPrefix` señala decisiones emitidas mientras ambas ramas eran indistinguibles. `maxPrefixOutputDifference` revisa las salidas de las redes, y `differentAnnouncementInCommonPrefix` compara las decisiones. Una decisión idéntica en ese intervalo todavía puede ser incorrecta en ambas ramas.
- Las bandas de `byTime` se basan en la fecha de cruce individual, por lo que una intervención tardía puede pasar a otra banda. El riesgo de falsos se analiza separadamente en todos los controles. Si no hay ninguno, el límite superior unilateral del 95 % se calcula por escena, sin suponer 576 observaciones independientes.

## Reproducción

Desde Optica83 con el intérprete y el entorno del proyecto activos, en una copia de trabajo se puede ejecutar lo siguiente.

```sh
python -B externo/generar.py
python -B externo/pruebas.py
python -B externo/evaluar.py
```

La generación requiere solo NumPy y la biblioteca estándar. Escribe build/r83/externo.npz, build/r83/externo.json y externo/Huellas.json. Si el banco está disponible, omitir la generación para conservar las huellas. Las pruebas comprueban generación, parejas y métricas con salidas inventadas. La evaluación requiere los pesos y la política congelados de 83 y escribe externo/Resultados.json y externo/Lecturas.csv.

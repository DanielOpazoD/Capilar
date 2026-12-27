# 402 · Estimar el contraste con menor compresión

A partir de 390 se buscaron dos versiones del mismo flujo RGB antes de entrar al codificador, con identidad de mano, trayectoria, movimiento e iluminación y con discrepancia menor de 50 ms en la retirada detectada. Una regresión con regularización de cresta recibe señales de contraste local de 399, diferencias temporales y espaciales, inestabilidad y apoyo. Aprende a estimar por región el cambio necesario para parecerse a CRF 18 cuando la entrada es CRF 28. Se incluyen también ejemplos CRF 18 cuya corrección deseable es cero. Cada observación nueva se procesa por separado y sin informar el códec.

El ajuste usa 356 parejas de 18 manos. Se retienen 120 parejas de otras seis manos, las mismas manos de verificación de 394 para las redes. El error medio absoluto de contraste por ancla entre calidades baja de 1,961 a 1,896 en desarrollo y de 2,574 a 2,560 en las manos retenidas. En estas últimas, la corrección también desplaza la referencia CRF 18 en 0,283 unidades. Las distancias se calculan en coordenadas de contraste del modelo, sobre 38 ventanas y 13 zonas.

El pequeño cambio en las manos retenidas y el daño sobre la referencia desaconsejan sustituir todas las señales. Se conservan las 13 zonas sin corregir. Dos de los cuatro brazos reciben adicionalmente los 13 contrastes reconstruidos y la media, magnitud media y dispersión de la corrección. La predicción se limita a ±3 unidades de contraste. No garantiza recuperar información destruida. CRF 18 sigue siendo una referencia comprimida.

[Resultados](Compresion402.json) · [Ajuste y extracción](restaurar402.py) · [Parámetros](Pesos402.json)

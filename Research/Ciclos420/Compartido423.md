# 423 · Cuando los lectores coinciden y se equivocan

Este experto estima, a partir de un perfil completo del pulpejo, si el simulador programó una llegada en vez de una detención o ausencia de evento. Lee únicamente la matriz de 38 ventanas y 124 canales. No recibe el reloj de otros lectores, su decisión, la escena, la compresión, la duración real ni el gemelo al puntuar. Comparte el seguimiento y la entrada óptica con otros lectores. Por eso varias estimaciones concordantes pueden equivocarse juntas.

## Construcción

En las últimas ventanas se comparan dos intervalos contiguos de 1, 2 y 3 s cada uno. Se mide cuánto retrocede el déficit en las 13 regiones, cuántas mantienen el sentido del cambio, qué ruido hay, cuánto discrepan centro y periferia y si persiste la huella inicial después de quitar el cambio de color común. Se usan dos correcciones ópticas y seis series auxiliares. Las 132 características se expanden mediante el valor normalizado, su magnitud y la tangente hiperbólica. Una regresión logística regularizada aprende en cada video y también con las diferencias entre la llegada y su detención emparejada.

Los bancos abiertos de 400, 406 y 412 aportan 144 manos simuladas. Se descartaron 17 parejas de archivo o perfil idéntico. Por banco se asignaron 32 manos para el ajuste, 8 para seleccionar la intensidad de regularización y el peso de la comparación pareada y otras 8 para calibrar intercepto y pendiente. El ajuste final utilizó 1.888 perfiles, con 752 pares. La selección usó 480 y la calibración 478. Se penalizó también la confianza excesiva en controles al elegir la variante. La puntuación se calibra en la mezcla simulada, sin interpretación clínica.

## Diagnóstico abierto de 418

Se congelaron los pesos antes del diagnóstico. Entre los 960 videos, la comparación sobre las 384 parejas de llegada y detención otorga medio punto por empate.

| Estimador | Pares en orden correcto | AUC de llegada frente a detención | Brier global |
|---|---:|---:|---:|
| 411 | 92,4 % | 0,815 | 0,143 |
| 418, señal de evento | 91,9 % | 0,830 | 0,139 |
| 423 | 90,1 % | 0,795 | 0,156 |

Las seis falsas confirmaciones de 418 tuvieron una dispersión de 0,147 a 0,244 s, por debajo de 0,40 s. Se concentraron en cuatro manos. La puntuación de 423 fue 0,265 en una de ellas y al menos 0,675 en las otras cinco. En dos de los seis casos la detención obtuvo incluso mayor puntuación que la recuperación gemela. La mediana de 423 fue 0,765 en estas falsas confirmaciones y 0,715 en las 44 respuestas útiles.

Un veto con 423 inferior a 0,50 habría retirado una falsa alarma y nueve respuestas útiles. Entre las 64 abstenciones con 423 de al menos 0,80 había 53 recuperaciones y 11 controles. Por estos resultados, 423 debe estudiarse como complemento y no habilitar ni vetar mediciones por sí solo. El detalle por caso y los demás cortes exploratorios están en Compartido423.json.

## Reproducción local

Desde Research/Ciclos420 con los bancos históricos y los perfiles preparados se puede ejecutar lo siguiente.

```sh
. ./entorno.sh
"$P" -B compartido423.py
"$P" -B pruebas423.py
"$P" -B pruebas423.py --diagnostico
```

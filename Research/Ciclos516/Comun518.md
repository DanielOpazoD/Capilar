# 518 · Cuándo pueden equivocarse juntos los relojes

**Se conservan las cifras de 496.** En los cuatro bancos históricos, revisar una cifra mediante 513 y exigir además que la mediana de los tres relojes globales llegue a 8 s corregiría tres archivos de tres manos distintas. Los tres pertenecen al banco 496. Al excluir ese banco desaparece toda la mejora. La regla se registra para investigación, sin activar la corrección.

## Un fallo que motiva la prueba

En un archivo RGB de 514, la referencia simulada fue 7,733 s y 496 había dado 7,681 s. El cruce local a 8,218 s y su proyección de 8,5 s apoyaban juntos un aviso erróneo de ≥8 s. La dispersión interna de la red, 0,146 s, cumplía el requisito de 513. Sin embargo, los tres tiempos globales fueron 7,797, 7,848 y 7,761 s. El desacuerdo entre el análisis local y el global permitía detener el cambio. El banco se usó para formular esta hipótesis y cuenta como desarrollo.

## Mismo lado, error compartido

Se seleccionaron 412 archivos con seguimiento válido y T90 programado entre 7 y 8,5 s inclusive. Se calculó el error firmado de cada reloj respecto a ese T90. Las correlaciones de Pearson fueron 0,858 para `clock` y `boundary`, 0,734 para `clock` y `dual`, y 0,779 para `boundary` y `dual`. Se consideran una familia de predictores. Multiplicar sus probabilidades como si fuesen independientes podría exagerar la confianza.

Para describir el acuerdo estrecho usamos una desviación poblacional menor de 0,15 s entre las tres estimaciones puntuales. Esa medida difiere de la dispersión interna de la red usada en 513. La última pareja de columnas muestra los errores de lado si se confiara en la unanimidad dentro de ese subconjunto. Los denominadores excluyen los casos en que los tres tiempos quedan a ambos lados del límite.

| Banco | T90 entre 7 y 8,5 s | Acuerdo estrecho | Los tres <8 s y fallan | Los tres ≥8 s y fallan |
|---|---:|---:|---:|---:|
| 496 | 126 | 101 | 26/49 | 7/25 |
| 502 | 99 | 76 | 8/27 | 4/29 |
| 508 | 96 | 74 | 16/37 | 4/20 |
| 514 | 91 | 71 | 10/30 | 6/28 |
| Total | 412 | 322 | 60/143 | 21/102 |

Esta tabla describe relojes crudos antes de la decisión del lector. El veto tiene un coste potencial de cobertura. En especial, los tres tiempos tempranos pueden corresponder a una recuperación realmente prolongada.

## Efecto de revisar las cifras anteriores

Los cuatro bancos sintéticos comprenden 2.304 archivos de 256 manos. Los archivos de la misma mano comparten condiciones y versiones de compresión. La tercera columna cuenta las cifras breves de 496 correspondientes a tiempos reales simulados de ocho segundos o más.

| Banco | Archivos | Cifras breves que requieren aviso | Aciertos de revisión 513 | Falsas prolongaciones nuevas de 513 | Aciertos con 513 y mediana ≥8 s |
|---|---:|---:|---:|---:|---:|
| 496 | 864 | 21 | 6 | 0 | 3 |
| 502 | 576 | 7 | 0 | 0 | 0 |
| 508 | 432 | 12 | 1 | 0 | 0 |
| 514 | 432 | 3 | 0 | 1 | 0 |
| Total | 2.304 | 43 | 7 | 1 | 3 |

La combinación con la mediana evitaría la falsa prolongación de 514 y descartaría cuatro de las siete revisiones útiles. Ninguna revisión propuesta cambió controles. Las 10 cifras ya emitidas en controles por 496 persisten. Al variar el corte diagnóstico de la mediana por 7,90, 7,95, 8,00, 8,05 y 8,10 s se obtienen respectivamente 4, 4, 3, 2 y 1 correcciones útiles, todas en 496. La pequeña muestra y su concentración motivan mantener la corrección inactiva.

## Uso de la regla

[comun518.py](comun518.py) opera sobre una toma. Ante un **nuevo aviso** de ≥8 s, `veto` lo frena si falta seguimiento, si falta algún tiempo global válido o si los tres son menores de 8 s. El veto conserva las dos ampliaciones históricas de 514. Superar el filtro aún exige comprobar que se recupera el tejido. Ningún resultado previo se elimina. `upgrade` permanece desactivado. En `evidence`, `candidate` registra la hipótesis de combinar 513 con la mediana, `gap` es el cruce local menos la mediana global en segundos y `localLate` indica si tanto el cruce como su proyección alcanzan ocho segundos.

Desde esta carpeta, ejecutar `python3 -B -m unittest -v pruebasComun518`. Las [pruebas](pruebasComun518.py) verifican la invariancia al retirar etiquetas y metadatos, los datos incompletos y los valores del límite. La auditoría necesita los cuatro JSONL históricos. Imprime los recuentos en orden de T90 ≥8 s, T90 <8 s y control. Todos los resultados son de desarrollo simulado y requieren una evaluación independiente.

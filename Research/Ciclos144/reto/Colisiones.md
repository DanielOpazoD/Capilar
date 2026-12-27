# Dos desenlaces que comparten exactamente el mismo MP4

Una pareja del [reto de estrés](Intervalo.md) conserva los mismos bytes pese a tener dos trayectorias de referencia distintas. Se trata de las dos versiones sin intervención añadida de la mano sintética 6900052. Las dos observaciones siguen en el examen.

| Índice | Clave sintética | Referencia | Recuperación a los 10 s |
|---|---|---|---:|
| 0 | `cf574b796ffefea28a5e2b2c` | T90 de 6,014681 s | 96,2137 % |
| 1 | `260cae7a129702fb1b59aec6` | Detención sin cruce | 88,1141 % |

El SHA-256 de ambos MP4 es `8f79b7f4ff946ce2023eab3474802e435f6384d1db42b424cb541f00fd0607e8`. La [auditoría de integridad](../simulador/IntegridadGlobal.json) también comprobó la igualdad directa de los bytes. La coincidencia procede de los videos.

En los RGB anteriores al codificador sí había diferencias. Con índices desde cero, la retirada comenzó en el cuadro 143 y la primera diferencia de píxeles apareció en el cuadro 258. A 30 Hz equivale a 3,8333 s desde la retirada, 2,1813 s antes del T90 positivo. Se encontraron diferencias de un nivel sobre 255 en 185 de los 444 cuadros. El [verificador](gemelos144.py) reprodujo las huellas en archivos temporales y conservó los videos originales. Los perfiles de seguimiento también [resultaron iguales](../simulador/Perfiles.json).

Un lector determinista que solo reciba el MP4 debe tomar la misma decisión en los dos casos. Si se exige que nunca acepte una detención como recuperación, tendrá que abstenerse también en el video con T90 positivo. El máximo posible en estas condiciones es 383 de 384 recuperaciones del reto de estrés, un 99,74 %. Este límite se refiere únicamente a este banco sintético.

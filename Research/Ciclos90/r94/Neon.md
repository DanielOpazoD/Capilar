En el último ciclo previo a confirmación ciega evita rescates nuevos y desbloquea `strictGlobal` (actualmente empatado) atacando el MAE lento (0,71 s) y los dos falsos en detenida corta y cromática (voto 0,321).

**Corrección de tiempos sin rescates:** conserva la puerta base y entrena un ensamble en las 6 L4 con 2671 perfiles para predecir un residuo temporal acotado (pérdida Huber) solo en emisiones vigentes, ponderado por confianza para bajar errores ≥0,5 s en ≥6 s y rebote sin deteriorar rápidos.

**Incertidumbre explícita:** estima dispersión temporal del ensamble y probabilidad calibrada en los 960 perfiles, agrupando parejas por fecha. Las detenciones rozando 90% disparan la varianza y el déficit residual, facilitando vetar falsos.

**Selección por régimen:** contrasta centro con anillo, falange, 13 parches y calidad para detectar deriva cromática local y movimiento; elige rama (con o sin consistencia), corrector y veto por régimen (rápido, lento, rebote) verificando en 480.

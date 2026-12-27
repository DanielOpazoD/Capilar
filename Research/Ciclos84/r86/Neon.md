Para 86, prioriza atacar la causa raíz antes que nuevos vetos: **un corrector residual espaciotemporal del déficit sobre los 13 parches RGB acoplado a persistencia física**, como rescate aditivo preservando 85 intacto.

En lentos (≥6 s), la baja pendiente convierte 4 puntos de error cerca del umbral en desvíos >0,5 s y confunde cruces con detenciones previas al 90%, explicando 3/64 lentos y 0 pares.

Entrena un modelo compacto que prediga el residuo de déficit desde la crominancia de los 13 parches relativa a falange y anillo, con mayor peso alrededor del 90% y agregación espacial robusta para rechazar zonas afectadas por cambios de luz, destellos o actividad. Sobre esa curva, exige relajación monótona, consenso entre parches internos y cruce sostenido en ventanas consecutivas. Añade pérdida de consistencia entre parejas de igual fecha con y sin rebote, calibrando márgenes en los 1308 perfiles para preservar MAE y cero falsos nuevos.

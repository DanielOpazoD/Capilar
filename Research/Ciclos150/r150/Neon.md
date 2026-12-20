**Crítica de premisas.**
*Colapso H.264:* si CRF27 produce MP4 idénticos entre recuperación y detención al 88%, hay pérdida irreversible de información; ninguna red ni ruido sintético separa entradas iguales. Captura directa iPhone (AE/AWB fijos, sin CRF27, más bits) va primero.
*Resta en log-RGB:* correlación 0,966 de errores halo-falange no prueba deriva aditiva pura ni referencias inertes; ISP no lineal, sombras o perfusión en falange rompen la aditividad y restar puede borrar llenado lento real.
*12 redes y ruido correlacionado:* simular deriva temporal imita perfusión lenta (hundiendo cobertura) y elegir entre 12 modelos en 384 casos sobreajusta cero falsos.

**Hipótesis y falsación.**
El vaivén 51→13/123 (1 falso) delata deriva común en el umbral de 148; el límite al 88%, compresión. Antes de 12 redes, falsar: capturar sin CRF27 para verificar separabilidad 88–100%, y probar una red diferencial (solo halo vs. halo+falange) ante deriva no lineal heterogénea (falsada si falange sesga o cae cobertura).

**Combinación 136 y 148 (horizonte 10 s).**
Cascada validada por sujeto, confirmando antes de fechar: exigir invariancia a deriva bilateral y variación sobre cuantización; priorizar 148 para fechar y rescatar cobertura de 136 solo si supera esa puerta y concuerda con la red diferencial, sin falsos nuevos.

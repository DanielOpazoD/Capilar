**Peligro 1 (extrapolación disfrazada):** En videos sintéticos, predictor causal y partículas pueden invertir pendiente inicial y cinética del simulador, batiendo al prior de reloj sin píxeles antes del cruce. Eso simula evidencia y subestima «sin cruce» bajo deriva (falso previo), amenazando el 0/1056.

**Peligro 2 (parada circular y acoplamiento):** Calcular la utilidad de esperar 0,5 s con la propia incertidumbre es circular: la sobreconfianza emite prematuramente. En 6968 perfiles, las 13 zonas por episodio se correlacionan y afinar umbrales en desarrollo previo sesga el riesgo ante el examen cerrado.

**Pruebas falsables:** (1) *Meseta contrafactual*: truncar prefijos precruce; si supera al reloj condicional en T90 futuro, o emite ±0,5 s al prolongarlos con deriva, extrapola. (2) *Espera empírica y física perturbada*: contrastar utilidad predicha versus ganancia real de esperar 0,5 s validando por episodio (13 zonas juntas), y alterar cinéticas para detectar dependencia del simulador.

**Mejoras prácticas:** Calibrar las 38 ventanas en pliegue disjunto del ajuste de parada, anclar falsos en controles y deriva al estándar 172 (0/1056) y mejorar cobertura sobre 170/864 (151 <0,5 s) manteniendo sellado el examen.

**Idea original (Certificado por continuación adversa):** En cada prefijo, bifurcar partículas y predictor hacia futuros adversos (meseta o deriva). Emitir ±0,5 s solo si su probabilidad sobrevive al peor futuro; la brecha nominal-adversa mide extrapolación remanente y justifica esperar 0,5 s.

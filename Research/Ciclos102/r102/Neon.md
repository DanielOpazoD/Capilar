**Criterio:** La corroboración genuina confirma con el futuro una transición ya visible hasta T90; la alucinación retrospectiva usa un evento posterior (cambio cromático desde 9.1s) para recalibrar el déficit (10.39% a 8.8%) y retrodatar el cruce (8.71s) sobre una meseta plana (89.14%).

**Prueba falsable:** Crea prefijos gemelos con detenciones reales y cruces tardíos genuinos (T90≥8s): congela hasta t0 e injerta sufijos planos frente a saltos cromáticos tras t0. El verificador falla si admite retrodataciones (T90<t0 sin cierre causal previo), pierde sensibilidad en cruces tardíos o suma falsos positivos en controles reservados.

**Sesgos:**
1. *Fuga temporal:* normalizar señal o asíntota con los 9.75s completos, o entrenar prefijos con T90 no causal, filtra el futuro.
2. *Censura derecha:* exigir confirmación fija tras T90 penaliza cruces tardíos.
3. *Herencia y sobreajuste:* heredar v85/v97 acumula falsos irreversibles; calibrar sobre +6 aciertos y 1 falso en 576 controles sobreajusta al artefacto de 9.1s.

**Política:** Impón preprocesado causal por ventana k (1–38) y calibra umbrales por horizonte k a tasa fija de falsos positivos, sin margen futuro fijo. En 9.9s rechaza si hasta min(T90+0.25s, 9.75s) falta cierre causal del déficit o si el salto de evidencia nace después. Aplícalo al delta de v99 y audita herencias.

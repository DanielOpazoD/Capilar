**Cuestionamiento del diseño**

1. **Restauradora H264 y puerta:** Contradice la captura directa en iPhone. Con tejido detenido bajo 88,31 %, cualquier sesgo o salto de puerta puede cruzar T90. Pares sintéticos H264 frente a RGB tampoco modelan derivas del ISP (autoexposición, balance, filtrado temporal).
2. **Evidencia posterior (0,5 a 1 s) y controles emparejados:** Bajar de 83/378 a 6/378 respalda observar tras T90, pero validar candidatas acopla errores previos y recorta más la baja cobertura (127/864). Emparejar controles induce atajos y no garantiza separar derivas lentas reales (~4,31 s).
3. **Bordes opuestos y textura:** Dos fallos en antebrazo no calibran el filtro; desenfoque o pulpejos lisos elevarán falsos rechazos.

**Contraste falsable sin fuga**

Divide por sujeto, sesión, teléfono e iluminación; congela detector, filtros y umbrales antes de prueba, sin compartir controles emparejados. Con exposición y balance bloqueados en captura directa, haz ablación: sin restauradora, sin filtro geométrico y con pendiente paramétrica frente a red posterior, usando controles no emparejados de deriva y otras zonas cutáneas. Falsación: descarta todo módulo que no supere esa base (falsos o fracción <0,50 s) a igual o mayor cobertura.

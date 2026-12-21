**Revisión Capilar 216–220**
Rescatar 342 fechas correctas entre 687 rechazadas sin arrastrar 176 errores ≥1 s ni repetir el falso positivo 202/214 (detención al 89,65 %) exige congelar umbrales en campañas de desarrollo, sin usar exámenes para ajustar.

**Reducir selección temporal**
El límite de 9,9 s y los prefijos (211: 15/352) sesgan hacia T90 cortos e inducen parada oportunista:
1. Estratificar cobertura y error (<0,50 y ≥1 s) por terciles de T90 y margen a 9,9 s, vetando mejoras solo en curvas rápidas.
2. Fijar gasto secuencial de error por prefijo y confirmar meseta tras el cruce.
3. En contraste pareado, emparejar recuperaciones completas con detenciones (86–89,8 %) de igual pendiente y duración.

**Reducir sobreconfianza correlacionada**
En cada cierre (38), 13 zonas, 2 referencias, 4 lectores y aumentos comparten iluminación, compresión y retirada; promediarlos subestima la incertidumbre:
1. Validar dejando campañas y cierres completos fuera, optimizando la peor campaña.
2. Agregar zonas y lectores por cuantiles conservadores en bloques disjuntos, descontando deriva de las 2 referencias.
3. Calibrar probabilidades absolutas fuera de muestra tras el contraste pareado, sin contar aumentos como evidencia independiente.

**Dos falsaciones (desarrollo)**
1. *Frontera sub-90 %*: probar detenciones sintéticas (86–89,8 %) y curvas lentas emparejadas; se falsa ante cualquier falso positivo, rescates con error ≥1 s o caída en el tercil lento.
2. *Información insuficiente*: degradar compresión y truncar prefijos antes del T90 real; se falsa si la abstención no crece monótonamente o sobreviven aceptaciones precruce con consenso de lectores.

**Control negativo de convergencia (videos reales sin T90)**
Evaluar convergencia de prefijos (211→214) y consenso de 4 lectores en parches de las 2 referencias o piel no comprimida durante 9,9 s tras retirada. Persisten sombra, autoexposición y compresión sin llenado capilar: cualquier convergencia estable delata artefacto global; exigir 0 % de rescates.

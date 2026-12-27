# Capilar 267 · ¿Se sigue el mismo punto al reaparecer?

[Diseño previo](Protocolo.md) · [Prueba del enlace verificado](Extension.md) · [Control de deformación](Deformacion.md) · [Recuentos](Seguimiento.json)

La posición y el diámetro iniciales están dados. Una localización correcta está a no más del 5 % del diámetro de la posición programada. La sustitución se cuenta cada vez que el método acepta una posición estando oculto el dedo. Es un error de identidad, distinto del falso positivo de T90. Todas las secuencias se evaluaron aparte del lector de tiempo.

## Examen de 64 texturas nuevas

Cada mano interviene en cuatro escenas de 121 cuadros a 12 Hz. Los movimientos permiten que la punta gire y se desplace. Se prueban la vista de tres dedos, una sustitución breve, un guante y una sustitución permanente. En una cuarta parte de las manos la textura del sustituto incluye un 68 % de la textura original.

| Método | Correctos / 25.152 visibles | Desviados | Perdidos | Aceptados / 5.824 ocultos | Reapariciones recuperadas / 128 |
|---|---:|---:|---:|---:|---:|
| Flujo desde el inicio | 9.681 | 238 | 15.233 | 587 | 116 |
| Enlaces de hasta 100 ms | 20.852 | 3.625 | 675 | 4.983 | 121 |
| Textura inicial en dos zonas | 25.152 | 0 | 0 | 0 | 128 |

El enlace corto sin control puede seguir al vecino. El método de dos zonas verifica simultáneamente la posición y el relieve normalizado del pulpejo y la falange mediante correlación y registro subpíxel. En el desarrollo la variante inicial sin el último control aceptó 508 de los 2.184 cuadros ocultos. El criterio corregido se fijó en c58ca11 antes de evaluar las 64 manos. El único cambio posterior en identidad.py expone la coordenada candidata al experimento adicional y conserva el mismo retorno.

## Por qué desconfiar del resultado perfecto

El patrón sintético permanecía rígido. En cambio, en 18 clips dorsales previos la correlación con la textura de inicio solo persistió en 684 de 1.080 cuadros. Se ensayó permitir una comparación con el último cuadro aceptado si el inicio sigue aportando una localización coherente. La textura reciente confirma una posición calculada desde el inicio. No acumula desplazamientos. Las 24 texturas rígidas nuevas no separaron estos dos métodos.

Se añadieron otras 16 manos con expansión local, cizallamiento, desenfoque y ruido. La coordenada central programada se conserva. [Resultados completos](Deformacion.json).

| Prueba | Textura inicial | Inicio y enlace verificado |
|---|---:|---:|
| Cuadros correctos en el ensayo deformable | 424/6.288 | 3.677/6.288 |
| Aceptados con el tejido oculto | 0/1.456 | 0/1.456 |
| Reapariciones recuperadas | 0/32 | 0/32 |
| Cuadros aceptados en clips dorsales | 684/1.080 | 919/1.080 |

En los clips dorsales el enlace sin verificación aceptó los 1.080 cuadros y el registro directo aceptó 1.079. Los cuatro métodos siguieron correctamente la traslación entera añadida en todos los cuadros aceptados en ambas vistas. Esto prueba que el resultado se desplaza con la imagen. Un punto equivocado también podría pasar la prueba. Los clips no tienen una etiqueta independiente del punto material. Se incluyen solo agregados públicos. El video personal permanece fuera del paquete.

**Conclusión.** Con deformación, el enlace aporta continuidad mientras el tejido sigue visible. Recuperar la identidad tras una interrupción sigue sin resolverse. Antes de usar este procedimiento para dar cifras hace falta comprobarlo con deformaciones y oclusiones reales y localización independiente. Los cuadros vecinos y las variantes de una misma textura están correlacionados.

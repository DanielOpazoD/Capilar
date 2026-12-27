# ¿Qué sabemos cuando decimos que el pulpejo se rellenó?

**La afirmación más defendible es que el color de una región que se blanqueó volvió a acercarse a su referencia, en un intervalo medido desde la retirada visible.** Para decir cuánto flujo recuperó la microcirculación o qué riesgo tiene una persona se necesitan otras mediciones y estudios. Una curva RGB, incluso perfecta, carece de esa información por sí sola.

La pregunta práctica de Daniel es qué puede saberse antes de que termine la observación de 8–10 segundos. Para ese uso, dos tiempos mucho mayores reciben la misma presentación si se puede sostener el límite. Esto expresa una preferencia sobre la utilidad de seguir midiendo. La equivalencia de riesgo entre esos tiempos es una hipótesis distinta.

## Cuatro niveles de conocimiento

| Nivel | Qué podemos defender | Qué falta |
|---|---|---|
| Registro | En unas coordenadas del video cambian los valores RGB y conocemos los tiempos de los cuadros. | La cámara modifica exposición, balance de blancos, gamma y compresión. Los números del archivo no son una medida calibrada de luz. |
| Evento | Hay una retirada, una huella pálida y una evolución espacial compatible con recuperación. | La descompresión real puede preceder o seguir al movimiento. Parte de la recuperación puede ocurrir oculta. Cabe cambiar de dedo o perder tejido en el registro. |
| Medición | Con dos referencias de color defendibles se puede estimar el tiempo de cruce del 90 % en la misma zona. | La palidez máxima puede no verse. Una cola truncada o hiperémica puede dar una referencia final equivocada. |
| Interpretación | El tiempo describe la respuesta óptica periférica a esa maniobra en esas condiciones. | Su asociación con perfusión sistémica, tratamiento o pronóstico debe demostrarse por separado. |

Si C es un contraste de color orientado hacia la recuperación, la fracción óptica se define por (C(t) − C pálido) / (C final − C pálido). El reloj comienza en el primer movimiento de retirada. El cruce se fecha cuando la trayectoria estimada llega a 0,90. El 90 % es la convención de Capilar. La proporción de sangre que volvió y la fracción a la que se detendría una persona con cronómetro son preguntas abiertas.

Que el color de reposo concuerde ayuda a detectar errores. El reposo no sustituye la meseta. Si el denominador es muy pequeño o la referencia final no se sostiene, la fracción es inestable. Si las imágenes de una pausa son iguales a las de una detención hasta el segundo 6, todos los métodos causales deben conservar esa ambigüedad hasta que aparezca información nueva. Más ejemplos no permiten deducir el futuro idéntico de dos historias que luego divergen.

## Qué huella buscar

El brillo es una propiedad que vemos. El reflejo especular es una de sus causas. Una zona pálida, un cambio de exposición y una reflexión pueden aumentar el brillo. La reflexión puede coexistir con una recuperación verdadera.

| Pregunta | Señal que se puede buscar | Explicación rival o prueba que falta |
|---|---|---|
| ¿Qué dedo recibió la presión? | Punto de contacto, área tapada, trayectoria del operador, continuidad de los contornos del pulpejo. | Un vecino cambia a la vez. Alterar solo el vecino y exigir que la lectura del objetivo se conserve. |
| ¿Se produjo blanqueamiento? | Cambio local de la huella al destaparse, amplitud respecto de la piel de referencia y consistencia entre sectores. | Un guante puede ocultar el inicio. Un control sin blanqueamiento debe quedar sin cifra. |
| ¿Qué se movió? | Comparar el desplazamiento del centro de la mancha en coordenadas de la cámara y en coordenadas del dedo. | La reflexión puede deslizarse o permanecer fija. Una deformación del pulpejo también mueve su textura. |
| ¿Cambió la mezcla de colores o solo la intensidad? | Evolución de rojo frente a verde y azul, luminancia, saturación y contraste respecto de dos sectores de falange. | Un reflejo teñido o un ajuste automático pueden imitar una variación cromática. Mover solo la fuente de luz. |
| ¿Se trata de una evolución local coherente? | Extensión de la zona, gradiente centro-borde, variación entre puntos, orientación y retrasos entre regiones. | Queda por verificar si el orden espacial se repite en la misma persona. Nunca se exige que el relleno proceda siempre del centro o del borde. |
| ¿La recuperación se frenó o terminó? | Mantener cada predicción intacta hasta observar su resultado. Examinar errores con signo a 1, 2 y 4 s. | Una pausa corta puede parecer una meseta y una detención al 89 % puede producir una meseta perfecta. |
| ¿La respuesta llegó a tiempo? | Separar el T90 calculado, el momento de emisión y el final de la grabación. | Acertar retrospectivamente después de agotar el plazo queda fuera del objetivo operativo. |

### Mapa que existe hoy en el laboratorio

La imagen se normaliza a 90 × 160. Se ajusta una plantilla de contornos a la imagen del dedo y se estima una traslación por visita. Cada punto resume 16 muestras subpíxel. Hay 25 puntos alrededor del contacto estimado, 25 cerca de la punta y 36 en la falange, en dos bloques de 18. Los dos primeros grupos se pueden superponer. Son 86 centros de muestreo correlacionados, además de una referencia de fondo. La orientación inicial y el radio sitúan el mapa. El seguimiento por traslación no reconstruye toda la deformación tridimensional.

La red de 47 resume los parches en cuatro señales. El ensayo espacial conserva diferencias entre puntos y el desplazamiento de su centro. Son ramas distintas. Los puntos dibujados en el visor son posiciones de muestreo, no capilares detectados. La señal del contacto usa cambios logarítmicos en rojo frente a azul y verde. Su valor en la gráfica es un contraste sin unidades físicas calibradas.

## Qué suponemos sobre fisiología y clínica

- **Fisiología.** La compresión modifica el contenido sanguíneo superficial y la liberación permite su recuperación. La respuesta puede sobrepasar el color basal. La espectroscopia con polarización cruzada ha descrito esa fase y permite reducir luz reflejada en la superficie. El estudio metodológico citado incluye la frente y equipo específico. No demuestra que una cámara corriente pueda aislar ese componente en el dedo. [Estudio de reflectancia difusa](https://pmc.ncbi.nlm.nih.gov/articles/PMC5755519/).
- **Fisiopatología.** La temperatura, el tono vascular y la situación local pueden modificar la respuesta. En adultos hay variación con la edad y la temperatura. En un modelo humano de inflamación inducida hubo fases de prolongación y acortamiento, y 14 de 25 participantes alcanzaron el límite instrumental de 10 s en una evaluación. Ese resultado no es directamente generalizable al shock séptico. [Factores ambientales y del participante](https://pubmed.ncbi.nlm.nih.gov/18082783/) y [estudio experimental de 2026](https://pubmed.ncbi.nlm.nih.gov/42706575/).
- **Clínica.** El protocolo de ANDROMEDA-SHOCK empleó la cara ventral de la falange distal del índice, un portaobjetos, 10 s de compresión y retorno visual al color habitual. Usó más de 3 s como criterio de alteración. Sus 10 s son de presión. La ventana de Capilar empieza después, y su T90 requiere una comparación directa con ese criterio visual. [Protocolo de ANDROMEDA-SHOCK](https://pmc.ncbi.nlm.nih.gov/articles/PMC5913056/).
- **Pronóstico.** La capacidad aislada del tiempo de relleno para discriminar mortalidad fue limitada en un metaanálisis de adultos. No encontré una demostración de que el riesgo tenga una meseta universal desde los 8 o 10 s. No asignamos una categoría de gravedad ni un desenlace individual. [Metaanálisis de 23 estudios](https://pmc.ncbi.nlm.nih.gov/articles/PMC10693708/).

## Qué piensan los tres revisores

**Fable 5.2** cuestiona si la variabilidad de la maniobra domina a la del individuo. Propone medir repetibilidad antes de interpretar un incremento de precisión en simulación. **Gemini Neon** prioriza seguir la huella en coordenadas del tejido y cuestiona la elección del 90 % en una cola plana. Propone explorar una constante temporal. **Astra** mantiene el T90 acordado, deja la constante temporal como comparación y separa detección de reflejo, evidencia de recuperación y certeza del cruce. Una constante de tiempo y un T90 solo son intercambiables si la familia de curvas lo permite. Las opiniones son hipótesis, no tres validaciones independientes.

## La prueba que más información aportaría

En grabaciones consentidas y sin identificadores, registrar la misma maniobra desde dos ángulos sincronizados y, si se dispone de ella, una referencia óptica polarizada. Mantener fijo el reloj de captura. Para estudiar la retirada por separado se necesita una referencia de contacto o presión independiente. Comparar primero las dos vistas de la misma maniobra. Después estudiar repeticiones con distinto operador, guante y luz, documentando temperatura, duración de la presión, sitio, cámara y condiciones. Alternar el orden, controlar el efecto de las repeticiones y separar por participante el desarrollo y el examen. Una lectura humana cegada aporta una comparación clínica, no la verdad física automática.

Si cambiar solo la cámara altera el tiempo o la posibilidad de obtenerlo, hay una limitación óptica. Si cambia al repetir la maniobra, todavía hay que separar variación biológica y variación del operador. Si dos referencias independientes no concuerdan sobre el final, se debe estudiar el criterio de finalización antes de afinar la red. La comparación de desenlaces requiere otra cohorte con seguimiento y un plan clínico independiente.

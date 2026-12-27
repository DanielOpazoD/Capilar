`larga` (0,392) solapa con `detenida corta` (0,361), impidiendo bajar el umbral global sin falsos.

**Preferencia en 92:** Conserva el regresor temporal de 91 (protege MAE) y entrena una compuerta con pérdida logística pareada con margen sobre logits independientes: recuperación frente a gemela detenida y negativos duros (`detenida corta`, cromática, destello). Usa déficit estimado, fase y relojes del lector anterior para distinguir meseta temprana incompleta de cierre tardío, calibrando umbrales rápido y lento aparte en los 960 perfiles con cero falsos nuevos.

**Evitar artefactos de emparejamiento:** Mezcla negativos cruzados de otras manos, iguala ruido tras divergir, aplica jitter temporal asimétrico contra costuras de detención y selecciona por AUC no emparejada en los 480 perfiles.

**Desacoplar deriva y lentas:** La deriva es modo común; la reperfusión, local en eje hemoglobina. Residualiza log RGB del centro sobre anillo, falange y gradiente radial de 13 parches, con deriva común sintética e invariancia del logit.

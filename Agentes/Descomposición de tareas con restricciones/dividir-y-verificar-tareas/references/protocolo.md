# Descomposición de tareas con restricciones

Conservá el encargo original y distinguí siempre lo que decide el modelo de lo que resuelve el programa. El método sirve cuando una tarea mezcla interpretación, selección de recursos y compatibilidad entre decisiones. El ejemplo de Fresno está en [el caso documentado](fresno.md).

## Definir la prueba

1. Registrá las fuentes, la unidad de trabajo, el estado inicial, los requisitos duros y qué significa terminar. Elegí un criterio de preferencia solo si el usuario lo dio o si lo declarás como supuesto. Separá la validez de la calidad.
2. Conservá una prueba de control con el encargo sin dividir. Si alguien entregó posiciones, una agenda resuelta o una lista ya asignada, tratala como ayuda. El inventario de recursos y sus propiedades se puede compartir. Mantené las mismas entradas, el mismo modelo y el mismo límite de tiempo al comparar.
3. Leé las [plantillas de mensaje](plantillas.md) cuando prepares una ejecución. Pedí primero observaciones con fuente y unidad. Conservá incertidumbres. Pedí la selección de categorías en otro turno, con nombres y usos visibles. No mezcles selección, ubicación y renderizado en una sola respuesta.

## Elegir cuánto dividir

- Probá primero una consulta para las decisiones independientes de un mismo tipo. Si falla, separá por objeto o por dependencia. Retirar contexto útil puede empeorar el resultado. Compará con una consulta idéntica a mayor capacidad antes de culpar al tamaño de la ventana.
- Conservá fuera del chat el estado validado. Enviá a cada paso solo el fragmento pertinente, las decisiones ya fijadas que limitan el paso y las alternativas actuales. Evitá copiar razonamientos, respuestas fallidas y ejemplos que adelanten una solución.
- Si la salida repite la misma opción, controlá por separado las respuestas previas y la visibilidad del catálogo. Si la pieza es correcta pero su ubicación falla, dividí la decisión espacial o introducí un comprobador. Cambiá una variable por comparación.
- Dejá de dividir cuando ya se cumplen los criterios o una rama más fina no mejora la comprobación. Registrá llamadas, tiempo total, errores y partes reutilizadas.

## Dos modos de uso

**Solo mensajes.** Pedí propuestas por etapas. El modelo puede escoger cualquier candidato del dominio. Conservá sus decisiones sin arreglarlas a mano. Evaluá por separado con un comprobador o una rúbrica posterior. Si falta medición, identificá el resultado como propuesta sin verificar.

**Con restricciones.** Definí las reglas antes de pedir la decisión. Si hay pocas posibilidades, podés usar [el selector finito](../scripts/continuaciones.py) o el solucionador del dominio. Excluí una decisión solo si infringe una regla o no admite completar lo restante. Si hay una única alternativa, registrá que el programa la impuso. Si no queda ninguna, devolvé las restricciones en conflicto. Nunca relajes una restricción en silencio.

Cuando una preferencia se pueda medir, compará al modelo con elegir el primer candidato admisible y con minimizar esa medida. Si el cálculo elige todo, atribuí esa elección al programa. Si la herramienta solo comprueba el próximo paso, no prometás que será posible terminar la secuencia.

## Verificar y comunicar

Volvé a leer el entregable real. Contrastá cada requisito con datos observados y guardá por separado los cambios posteriores. Distinguí un fallo de infraestructura de una propuesta incorrecta. Mostrá una tabla con el resultado original, el resultado por etapas y el resultado con restricciones, incluyendo los fallos y tiempos. Una repetición idéntica respalda reproducibilidad local. Para evaluar transferencia, probá otra entrada sin adaptar las reglas después de verla.

El [ejemplo de asignación](asignacion.json) se comprueba sin IA con `python -B scripts/continuaciones.py references/asignacion.json` desde la carpeta de la skill. Usá este formato únicamente cuando los recursos son discretos y las reglas se expresan como capacidad y opciones por tarea. La lista admisible limita la salida del programa. Nunca constituye evidencia de que el modelo descubrió por sí solo las reglas.

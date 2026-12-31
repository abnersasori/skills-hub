# Amueblar por turnos

En Skills Hub, abrí Agentes → Descomposición de tareas con restricciones → Usar Qwen → Por turnos. Podés adjuntar una planta PNG como la de [Ciprés](file:///@BODY_DESIGN_ASTRA_ROOT@ Sin adjunto se usa el plano vacío de Fresno. Los perfiles anteriores siguen disponibles.

Desde la carpeta de esta habilidad se puede usar la misma entrada de la aplicación.

    python -B scripts/qwen.py --modo turnos --adjunto "plano.png" "Amueblá toda la vivienda con el escritorio junto a una ventana, el sofá frente al televisor y el fregadero bajo la ventana."

## Cuándo elegir cada modo

**Por turnos** pide una ubicación completa en cada consulta de posición. **Qwen divide** agrega una elección por grupo. El modelo puede fijar pared y punto en un solo turno o reservar una pared y resolver su posición en otra consulta. Mantiene el mismo encargo. La elección del siguiente mueble también queda registrada. Podés usar la segunda modalidad desde el mismo panel o desde la carpeta de esta habilidad.

    python -B scripts/qwen.py --modo flexible --adjunto "plano.png" "Amueblá la vivienda con el escritorio junto a una ventana, el sofá frente al televisor y el fregadero bajo la ventana."

Consultá `division.json` para rastrear cuándo se dividió un turno y `estado.json` para identificar qué se aceptó. Cada ejecución dispone de 600 segundos. En Tilo, 11 de las 18 posiciones se decidieron en dos pasos. Esa libertad requirió 30 respuestas en total, frente a 19 con paso fijo. Para un límite de tiempo estricto conviene empezar con **Por turnos** y revisar la auditoría antes de pasar a la escena.

Los dos modos reconocen un plano compatible con siete zonas y un inventario preasignado de 18 grupos. El programa genera los puntos permitidos y comprueba sus consecuencias. Qwen decide entre ellos. Una preferencia que no figure en `condiciones.json` requiere comprobación aparte. El experimento de ocho plantas también usó `taller.py` para ofrecer ocho materiales en cuatro consultas. Es un paso específico del ensayo.

Abrí [el artículo local con el lector de código y las plantas](file:///@BODY_DESIGN_ASTRA_ROOT@ [el detalle de Tilo](file:///@BODY_DESIGN_ASTRA_ROOT@ o [el paquete de verificación](file:///@BODY_DESIGN_ASTRA_ROOT@ Los registros de Junco y Nido separan el primer intento de la prueba posterior con paso fijo.

## Qué decide Qwen en Por turnos

Qwen 3.5 de 2B elige la primera pieza. En cada consulta posterior recibe la meta, el estado de su habitación y las posiciones que pasan los controles locales. Devuelve una coordenada y el nombre de la pieza siguiente. El orden se vuelve a elegir tras una corrección. El tamaño de cada paso es fijo, un grupo. Qwen no escribe Python ni maneja el escritorio. No hay otro modelo durante la ejecución.

La pared se indica con N, S, E u O. La cifra es el porcentaje del tramo útil, horizontal de izquierda a derecha o vertical de arriba abajo. El centro del tramo se indica con 50. El retiro perpendicular lo proporciona el catálogo de reglas. En el archivo de estado se conserva la coordenada pedida y su conversión al eje que usa el motor.

## Qué decide el programa

El lector recibe el PNG y reconstruye cotas, muros, giros y huecos. Se requieren los siete recintos del [formato de vivienda](vivienda.md). El programa ya conoce las 18 familias, sus dimensiones y sus habitaciones. Los altos sin cota son supuestos.

Python computa el espacio de zócalo con el espesor medido, el vuelo de la moldura y una reserva de 4 mm. Conserva los retiros de mesas, escritorio y sofá. Las posiciones se presentan en un orden mezclado reproducible, sin puntuación de diseño. Una búsqueda acotada comprueba que sea posible continuar en la habitación. Las posiciones provisionales de esa búsqueda nunca se pegan al plano de salida. Si hay un conflicto se comunica el motivo y se consultan alternativas. Una opción única se atribuye a las restricciones. Una búsqueda agotada no prueba imposibilidad física.

Las relaciones explícitas de texto se interpretan mediante reglas locales de Python en criterios_pedido.py. Se aplican solo a frases compatibles. El perfil reconoce, por ejemplo, «fregadero bajo la ventana», «escritorio junto a una ventana», «sofá frente al televisor» y «estufa contra la pared este». Para quedar bajo la ventana se exige que el centro del mueble se proyecte sobre el hueco y que su altura no rebase el antepecho. Para estar junto a la ventana se exige una proyección común en esa pared. Para estar frente a otro mueble, ahora se exigen orientaciones opuestas y que el eje de cada frente caiga dentro del ancho del otro. Una pareja con solo unos centímetros en común puede fallar. Son criterios de diseño. No constituyen normas de fabricación.

## Qué revisar

- condiciones.json registra las relaciones reconocidas. Si falta una frase, no des por verificado ese requisito.
- estado.json guarda la secuencia, las alternativas, el origen de cada decisión, los rechazos y lo que queda pendiente.
- Cada entrada y salida conserva la pregunta y la respuesta. Las consultas tienen un solo mensaje, contexto de 2.048 tokens y un máximo global de 600 segundos por encargo.
- auditoria.json comprueba accesos con radio de 300 mm, puertas de la vivienda y envolventes tridimensionales. La aceptación no certifica herrajes internos, instalaciones o desgaste. Revisá el resultado con sillas desplegadas.
- El GLB se vuelve a leer y se comprueban sus grupos, triángulos y huella. Si el control falla se conserva el diagnóstico.

Al evaluar si Qwen aporta valor, conservá un control sin modelo bajo las mismas reglas. Medí la diferencia de tiempo, las posiciones efectivamente distintas y el cumplimiento del pedido. Separá los ajustes al caso conocido de una prueba sobre una planta reservada. El porcentaje de veces que se eligió la primera opción no equivale a una fracción de inteligencia.

# Pomodoro con Qwen local

Abrí **Agentes → Agentes arquitectura → Usar Qwen → Pomodoro**. Adjuntá un [plano PNG compatible](vivienda.md), escribí una orden y pulsá **Ejecutar con Qwen**. La entrada de consola [qwen.py](../scripts/qwen.py) usa el mismo modo `--modo pomodoro`. Sin adjunto, se usa la planta vacía de Fresno.

El nombre Pomodoro describe una alternancia de trabajo y revisión. Aquí la unidad es el número de muebles resueltos. La pausa consiste en una consulta de evaluación con el reloj corriendo. La tarea sigue aunque cierres el artículo de resultados. Dejá abierto Skills Hub durante la ejecución.

## Qué se transfirió al modelo pequeño

El modelo de mayor capacidad ayudó a desarrollar el lector de planos, el catálogo, el procedimiento, los mensajes y las comprobaciones. Los ensayos en que se agotó el tiempo mostraron que convenía poder elegir un punto completo en una sola consulta. Al principio, el desarrollador cambió esa estrategia desde afuera en un segundo ensayo. Pomodoro ofrece ambas estrategias durante la ejecución y conserva la respuesta en que Qwen elige.

La transferencia ocurre a través del software. La analogía con la destilación describe el aprovechamiento de experiencia previa. Qwen conserva los pesos instalados en Ollama. No hubo ajuste de pesos, entrenamiento de un modelo estudiante ni diálogo con un supervisor remoto al ejecutar el encargo. El beneficio de cada herramienta requiere un control comparable sobre los mismos planos.

## Cómo sigue el encargo

1. **Leer.** El programa obtiene zonas, medidas y aberturas del PNG. El catálogo fija las dimensiones y asigna 18 familias a seis ambientes amueblados. La séptima zona es el distribuidor.
2. **Planear.** En la primera consulta, Qwen escoge qué grupo precede a los demás en cada ambiente y dónde iniciar. [grafo_tareas.py](../scripts/grafo_tareas.py) convierte esas elecciones en dependencias. Un ordenamiento topológico comprueba que el grafo dirigido sea acíclico. La lectura, la auditoría, los acabados y la comprobación final tienen dependencias predefinidas. El orden topológico de ejemplo es un certificado de aciclicidad. El orden real lo elige Qwen entre las tareas habilitadas.
3. **Administrar.** [pomodoro.py](../scripts/pomodoro.py) ofrece el saldo real, la duración reciente y dos estimaciones. Inicialmente supone 12 s por ubicación y un 60 % adicional si se separa la pared. Actualiza los valores con las últimas seis consultas de ubicación y cinco de porcentaje. Reserva ocho acabados en cuatro consultas, revisiones y 20 s para el cierre. El pronóstico es orientativo. La elección se hace en Ollama. Qwen decide entre punto directo o división opcional, contexto local o con resumen global y revisión dentro de 4, 6 o 9 grupos según lo que falte. Una alerta temprana si se proyecta un exceso puede pedirle reconsiderar. El programa conserva ambos métodos disponibles.
4. **Colocar.** Cada mensaje comienza sin historial de chat. La meta, el estado necesario y las opciones filtradas se reconstruyen desde datos comprobados. La ventana configurada sigue en 2.048 tokens. El consumo varía por consulta. La posición se expresa mediante pared y porcentaje del tramo útil. Cuando hay elección, Qwen puede descartar su propia propuesta. [por_turnos.py](../scripts/por_turnos.py) comprueba conflictos, giros, circulación y continuidad espacial. Un rechazo obliga a elegir de nuevo dentro del mismo plazo. Una opción única se atribuye a las restricciones.
5. **Revisar.** Una consulta independiente confronta el bloque con el pedido y la casa acumulada. El modelo puede conservar, pedir reabrir una pieza disponible sin sucesores confirmados u objetar la compatibilidad. Puede reabrir hasta dos piezas distintas por esta vía. La corrección queda como otro evento en el historial, sin introducir ciclos en el grafo. La última pausa también es obligatoria. Una objeción solo permite detener la sesión si el motor comprueba un conflicto concreto.
6. **Entregar.** Tras aprobar la auditoría, [acabados_qwen.py](../scripts/acabados_qwen.py) presenta cuatro pares de superficies. El programa aplica las fichas, comprueba que la geometría siga intacta, exporta el GLB y lo relee. El motor limita cada colocación a cuatro intentos, la auditoría a cinco pasadas y la sesión a 60 consultas y 600 segundos. Las revisiones consumen ese mismo presupuesto. No se inicia otra sesión para recuperar una fallida.

## Qué hacer ante una objeción

Aplicá el mismo criterio a toda planta admitida. El modelo opina sobre el bloque. El motor verifica el estado vigente con el plano, el catálogo y las relaciones reconocidas del pedido. No consulta ejemplos resueltos. Ante `incompatible` o un dictamen sin formato válido, comprueba cada pieza contra el ambiente y los giros, contrasta los pares de piezas y sus espacios de uso, evalúa las relaciones con todos sus miembros presentes y calcula el acceso con radio de 300 mm y las sillas recogidas. Una pieza pendiente no constituye una infracción. Agotar una búsqueda limitada tampoco prueba un choque.

Si se demuestra un conflicto, registrá la regla y los elementos afectados o el destino inaccesible. En caso contrario mantené las posiciones, seguí el grafo y avisá en el siguiente contexto que el bloque quedó conservado. Si ya están todos los grupos, pasá a la auditoría completa. Esta comprobación no elige posiciones ni materiales, no consume otra llamada a Qwen y no concede más tiempo. Los errores de transporte, el reloj y la auditoría de geometría detallada mantienen sus propios límites.

En `revisiones.json`, contrastá el `dictamen` de Qwen con el `efecto` aplicado. La `evidencia` registra la huella de las poses, cuántas piezas y pares se comprobaron, las condiciones evaluadas y pendientes, los accesos fallidos y los hallazgos. Una continuación decidida por el motor se atribuye al software. Contá por separado primeras ejecuciones, cambios preparados entre tandas y repeticiones. Un resultado solo prueba el comportamiento de esa versión en los planos ensayados.

## Qué inspeccionar

- `grafo-tareas.json` incluye las dependencias, el primer grupo elegido por ambiente, los nodos disponibles, el estado y la secuencia vigente.
- `estrategia.json` conserva la previsión en cada pausa, la respuesta y los cambios de método. Volver a elegir el mismo método cuenta como una confirmación.
- `estado.json`, `division.json` y `revisiones.json` separan las selecciones, las correcciones locales, el juicio por bloques y las restricciones. En caso de corte, `avance.png` es una vista parcial.
- Cada par de archivos `entrada.json` y `salida.json` conserva el mensaje, la respuesta, el coste en tokens y el tiempo. El texto del usuario aparece en los archivos locales. Revisalos antes de compartir.
- `auditoria.json`, `acabados.json`, `resultado.json`, `modelo.glb` y `resultado.html` permiten evaluar la entrega. El plano de avance por sí solo nunca acredita una casa terminada.

En un ensayo autónomo, fijá las entradas, las versiones, el límite y los criterios antes de empezar. Conservá todos los cortes y errores. No corrijas poses ni repitas una casa para reemplazar un fallo. Una modificación posterior del método pertenece a un ensayo distinto. Las relaciones conservadas entre turnos son resultado del trabajo conjunto del modelo, la memoria externa y las restricciones. Las comprobaciones de envolventes no certifican fabricación, herrajes ni ergonomía completa.

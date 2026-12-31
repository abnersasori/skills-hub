# Una planta, una orden y un modelo local

## Cómo usar el ejemplo

Abrí **Agentes → Descomposición de tareas con restricciones → Usar Qwen** en Skills Hub. En **A tu gusto**, elegí tus preferencias y pulsá **Ejecutar con Qwen**. Podés partir de este ejemplo.

> Amueblá la casa completa de Fresno. En la cocina quiero la estufa en la pared este, frentes de nogal y tiradores de acero.

El botón **Ver resultado** permite abrir la ficha con las comprobaciones y el plano. **Archivos** abre la carpeta de esa ejecución en Documentos → Skills Hub → Resultados Qwen. Cada ejecución tiene su propia carpeta. El panel trabaja con Python y Ollama local. No hace falta otro agente ni un servicio de automatización.

## Qué admite

- **A tu gusto** acepta solicitudes afirmativas con una elección por propiedad. Para la estufa podés indicar una pared norte, sur, este u oeste. Las opciones de frentes son nogal, roble o greige. Para tiradores podés usar acero, latón o negro. Escribí el nombre de la propiedad junto al valor. Una pared pedida puede quedar fuera del conjunto de soluciones. Si ocurre, revisá la incidencia. No se garantiza entender instrucciones adicionales.
- **Casa completa** repite el ensayo visual. La planta predeterminada es Fresno. Se consulta al modelo sobre las alternativas filtradas. Para solicitar acabados usá **A tu gusto**.
- **Réplica de cocina** reproduce el ensayo anterior de cuatro módulos. Tiene mensajes fijos y sus propias pruebas.
- **Adjuntar** admite una planta PNG de hasta 5,4 megapíxeles, con el mismo esquema ortogonal que [la muestra](file:///@BODY_DESIGN_ASTRA_ROOT@ Se necesitan las siete zonas del programa, varias franjas, muros oscuros, cotas de cuatro o cinco cifras en milímetros, ventanas en azul y arcos de puerta en naranja. La lectura depende del contraste. El software toma medidas del catálogo incluido. Otras tipologías, planos a mano, perspectivas y asignación libre de familias quedan fuera de esta versión.

## Cómo se reparte el trabajo

1. Python recibe la orden, prepara una carpeta nueva y mide los 600 segundos. Tesseract lee rótulos y cotas. OpenCV detecta ejes y huecos. Las alturas que la lámina no especifica se estiman. El inventario de la biblioteca aporta las dimensiones, las familias por ambiente y el modelo de cada una.
2. La biblioteca genera posiciones, evalúa espacios de servicio, descarta obstáculos y ordena hasta quince combinaciones por ambiente. La búsqueda es acotada. La falta de opciones no demuestra que sea imposible resolver la habitación.
3. La función `agrupar` reserva un 20 % del contexto. Separa decisiones que comparten un recurso o cuyo coste estimado excede el presupuesto. La suma de logaritmos en base dos se usa como aproximación a la variedad de alternativas. Los bloques se calculan de nuevo en cada tarea.
4. En el ensayo visual, cada petición incluye la meta, el avance, los grupos pendientes y una imagen con hasta tres opciones. Se conserva la respuesta, su procedencia y la prueba de circulación. Las selecciones forzadas se registran aparte. La casa original necesitó siete elecciones de Qwen y una revisión final.
5. En **A tu gusto**, Qwen interpreta el texto. Se cotejan los valores con la orden. La biblioteca aplica las restricciones antes de seleccionar la primera propuesta admisible y ajusta los materiales del mobiliario. Una segunda consulta recibe un diagrama de la cocina sin el pedido para identificar la estufa. Si discrepa de la posición geométrica, el panel avisa. No se mueve un objeto solo por una lectura visual.
6. Se prueban las puertas de paso cada medio grado, el recorrido de un disco de 60 cm, las envolventes entre grupos y la integridad de la malla. El GLB es un anteproyecto. Faltan medidas verticales de obra, servicios, apertura de cajones y bisagras, fabricación y validación normativa.

## Cómo leer el estudio

En el ejemplo de la casa, la primera alternativa determinista produjo un archivo idéntico al de las ocho consultas. Al permutar las opciones, las siete decisiones mantuvieron la primera letra. En catorce comparaciones con y sin imagen tampoco cambió el resultado. Eso limita lo que puede atribuirse a la visión. En el pedido de nogal, las dos políticas que aplicaron los mismos requisitos produjeron el mismo archivo y tardaron 151,24 y 47,09 segundos. Solo hubo un par del mismo encargo. Las mediciones no incluyen producir los videos.

En un control posterior Qwen recibió el pedido de nogal, medidas, programa y esquema de salida. Entregó 18 posiciones juntas y terminó en 139,75 s. Usó 1 301 tokens de entrada y 807 de salida en una ventana de 4 096. El verificador encontró 19 solapes, 7 incidencias de umbral y 6 de giro. La estufa quedó al sur. En estas condiciones, el fallo fue de distribución y seguimiento de la orden. El ensayo no permite concluir que cualquier petición única vaya a fallar.

El grafo conserva criterios, geometría, superficie y luz con entradas y salidas declaradas. Las fichas guardan por separado las magnitudes estimadas, calculadas, procedentes del CAD o basadas en muestras. No se ha identificado de forma individual qué agente configuró cada parámetro. La analogía con destilación se refiere a transferir criterios al software. No hubo entrenamiento, actualización de pesos ni una prueba de equivalencia general entre modelos.

Los renders se hicieron por separado con las cámaras de Furniture Design y perfiles de la biblioteca. El GLB que abre otro visor puede verse distinto. En el video se indican las decisiones de programación, los ensayos y los límites.

- [Informe y comparación visual](file:///@BODY_DESIGN_ASTRA_ROOT@
- [Documental completo con capítulos](file:///~/Videos/chat%20gpt/Furniture%20Design/Fresno%20-%20De%20una%20orden%20a%20la%20casa%20completa.mp4)
- [Comparación de dos ejecuciones con la misma orden](file:///@BODY_DESIGN_ASTRA_ROOT@

# Qué cambiar en un grafo

Cada variante explica una observación. Preferí una intervención pequeña que otra persona pueda refutar.

## Del planificador a los ensayos

**Plan base.** El experto prepara el catálogo de operaciones, sus contratos, las reglas obligatorias y ejemplos de estrategias probadas. Guardá una versión de referencia. El agente que recibe un encargo nuevo puede escoger prioridades, tamaño de bloque y dependencias dentro de ese espacio. Si el programa decidió algo por sí mismo, declaralo.

**Plan del encargo.** Leé la intención global, el material ya disponible y el costo de equivocarse. Derivá primero los parámetros compartidos y su procedencia. Diferenciá un valor suministrado, uno inferido y un valor predeterminado. Pedí al planificador un conjunto de subobjetivos con sus dependencias, qué puede cambiar cada uno y qué evidencia autoriza avanzar. Un bloque puede bastar. Dividí más cuando reduzca la dificultad de una decisión o permita comprobarla por separado.

**Reparto.** No hace falta iniciar un agente por bloque. El programa puede invocar al mismo modelo local con mensajes independientes, reconstruyendo el contexto desde el estado comprobado. Si hay varias operaciones disponibles, indicá si el modelo eligió una, propuso las dependencias o solo interpretó la entrada. Validá los operadores autorizados, las referencias a predecesores, la ausencia de ciclos y la ruta a la entrega. Reservá tiempo para unir, verificar y guardar.

**Ejecución.** Una ficha de trabajo describe lo que necesita saber el responsable del bloque. El siguiente ejemplo ilustra el mensaje de un adaptador. El JSON de grafo que recibe el motor conserva el [contrato de tres campos por nodo](contrato.md).

```json
{
  "objetivo_global": "Completar el acompañamiento de un proyecto editable",
  "nodo": "acompanamiento",
  "responsable": "modelo de la fase actual",
  "dep": ["reloj", "material_fijado", "estructura"],
  "estado": "revision_2",
  "alcance": "frase solicitada y sus dos uniones",
  "proteger": ["interpretacion_usuario", "partes_aprobadas"],
  "contexto": ["objetivo", "parametros_vigentes", "borde_anterior", "borde_siguiente"],
  "entrega": "propuesta de eventos para la pista elegida",
  "aceptacion": ["duracion_valida", "partes_protegidas_intactas", "revision_del_conjunto"],
  "intentos_restantes": 2,
  "devolucion": "La versión anterior prolongó el último evento fuera de la selección"
}
```

El adaptador sustituye los identificadores por los valores vigentes que el bloque necesite. Registrá aparte la versión de cada entrada y quién acepta la propuesta. El número de intentos del ejemplo es configurable.

### Qué hacer con la devolución

| Resultado | Acción en la pasada siguiente |
| --- | --- |
| Pasa los controles y la revisión no demuestra el conflicto alegado | Conservá el resultado y seguí. Registrá la duda si es útil para la revisión final. |
| Falta una prueba necesaria | Marcala pendiente o usá un verificador disponible. No conviertas una omisión en aprobación. |
| Hay un incumplimiento comprobable | Devolvé al bloque responsable la observación, el requisito y la zona concreta. Preservá las partes protegidas. |
| La persona expresó una preferencia | Incorporala con su alcance. No exijas que demuestre un error técnico para cambiar una decisión artística. |
| El resultado local es válido pero falla la unión | Revisá la interfaz entre bloques, el resumen compartido o la dependencia faltante. |
| Se repite el mismo fallo o se agota el margen | Cambiá de estrategia dentro del presupuesto o entregá el último estado válido con sus límites. |

Después de una corrección, compará las salidas efectivas. Volvé a evaluar los descendientes cuyos insumos cambiaron y las comprobaciones globales. Si cambia un parámetro global, identificá a todos sus consumidores. Una corrección local del acompañamiento puede dejar intacta la voz y exigir otra mezcla y escucha. Un cambio de tempo puede afectar a cada pista.

Cada ensayo es una versión del estado o un reintento acotado de una operación. Conservá acíclico el grafo de cada pasada. El controlador exterior decide la siguiente. El motor `grafos.correr` ejecuta una pasada completa de un DAG ya creado. La ejecución incremental, la escucha, la lectura del programa externo y la generación del plan las implementa el adaptador. Verificá esa diferencia antes de anunciar autonomía.

### Comprobación mínima del planificador

Probá un pedido con una idea libre, otro con material bloqueado y otro que obligue a corregir una unión. Comprobá que las decisiones o dependencias cambien cuando corresponda, que el estado protegido se conserve, que se abandone un bucle improductivo y que la entrega completa se pueda abrir. Si solo se reproduce una solución guardada, llamala repetición de un caso. Para atribuir planificación al modelo guardá su propuesta y el plan que aceptó el programa.

## Ajustar según los fallos observados

| Señal medida en desarrollo | Cambio para ensayar | Prueba que protege contra una falsa mejora |
| --- | --- | --- |
| Se omiten elementos, se trunca la respuesta o falla el formato | Separar por entidad o por decisión y limitar la salida | Contar elementos completos antes y después de unir |
| Cada parte es correcta pero contradice a otra | Pasar el dato que conecta ambas, conservar una frontera o añadir una dependencia | Mover el conflicto a la unión entre dos bloques |
| Se repite más contexto del que se aprovecha | Fusionar nodos contiguos o reutilizar un resultado verificado | Contar consultas y tokens totales, además del máximo por consulta |
| El agente revisa sin resolver | Acotar reintentos y pedir un contraejemplo verificable | Agotar el plazo en un caso imposible y conservar el mejor estado válido |
| Una regla acierta en el ejemplo y falla al cambiar orientación, nombre o escala | Convertir la constante en un parámetro leído de la entrada | Probar una familia que no participó en el ajuste |
| Aumenta la nota, pero falla el uso real | Revisar el criterio de aceptación en otra versión | Medir el artefacto final con una prueba que no llame al constructor |

## En cada bloque

Antes de reducir la ventana, contrastá formas de salida. Por ejemplo, si ocho clasificaciones se piden en una cadena, mantené las mismas ocho entradas y pedí una lista. En otra comparación, pedí una sola clasificación con o sin las otras entradas a la vista. Mantené fija la instrucción en esta segunda pareja. Medí tiempo, costo total, número de aciertos y lotes perfectos. El precio de más consultas puede anular la ventaja de un ligero aumento de aciertos. Reservá otra muestra para confirmar el método si modificás el ensayo a partir de sus resultados.

Dale al modelo la meta original, el estado confirmado que afecta al nodo, la decisión local, el formato y los límites restantes. Contabilizá también las repeticiones de contexto. El tamaño es un parámetro experimental. No hay una fracción universalmente óptima de la ventana.

Cuando el nodo solicita una revisión, pedí que señale la restricción, la observación y el conflicto. Ante una contradicción demostrada, devolvé sólo el dato necesario para corregirla. Si no aporta una incompatibilidad y las pruebas pasan, continuá. Una prueba ausente o un resultado inválido siguen sin resolver. Para repetir una verificación usá un intento acotado dentro del nodo o una nueva versión del grafo. No agregues un ciclo a las dependencias.

## Qué debe decidir el agente

El agente puede diseñar nodos, contratos, uniones y parámetros. Conservá las funciones seguras ya validadas y revisá la propuesta como datos antes de ejecutarla. Si un modelo elige entre tamaños ofrecidos, informá selección restringida. Si una regla de Python selecciona por puntuación, identificá esa decisión como determinista. Si un humano modificó algo, indicá en qué momento.

Cuando el costo de inferencia importe, añadí una política sin modelo, por ejemplo un clasificador fijo. Cuando la primera opción ya viene optimizada, aleatorizá el orden de opciones en otra prueba. Un segundo juez debe ignorar la identidad del sistema y el orden de los resultados. Preferí pruebas mecánicas del entregable si la propiedad es objetiva.

## Criterio de cierre

La función de selección predeterminada requiere que la nota media suba al menos el umbral declarado, sin reducir los casos completos ni aumentar los errores. Un empate conserva la referencia. Para buscar ahorro con calidad equivalente, definí antes un margen de calidad, la unidad de costo y la política de decisión. Adaptá tanto la selección como la verificación y documentá esa versión. Nunca elijas un ganador nuevo con la misma muestra que sirvió para confirmar.

Si un solo error invalida la entrega, activá un mínimo absoluto de casos perfectos en tu regla de aceptación. Un aumento de aciertos parciales de 11 a 21 sobre 48 puede dejar los seis lotes incompletos. Para usar el resultado en producción exigí la prueba de aceptación del servicio real.

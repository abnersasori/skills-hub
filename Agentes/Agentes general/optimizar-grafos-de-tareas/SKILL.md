---
name: optimizar-grafos-de-tareas
description: Aprender un procedimiento con el usuario y un agente experto, convertirlo en un planificador por bloques con ensayos y transferirlo a un modelo local. Usar para destilación indirecta, grafos de tareas, memoria con embeddings y pruebas comparables.
---

# Optimizar grafos de tareas

El objetivo es que, al retirar al agente experto, el modelo de destino y el software puedan completar un encargo nuevo. Conservá por separado lo que decidió la persona, lo que propuso cada modelo, lo que resolvió el programa y las pruebas que lo demuestran.

<!-- contexto-verificado:inicio -->

## Tres intentos sobre el mismo encargo siguen siendo un caso

Decidí antes de medir si evaluás un solo intento o la estabilidad de varios. `registrar` rechaza entradas idénticas aunque cambies el identificador. No cambies el plano para esquivar ese control.

Ejemplo de política previa para un adaptador de repetición. Definí un caso, tres corridas aisladas con semillas 13, 29 y 47, el mismo presupuesto total por caso y los mismos criterios para ambos grafos. Guardá cada salida, tiempo, coste y fallo. Si el motor no admite semillas, anotá el orden real.

El adaptador agrupa dentro del caso. Podés fijar antes que dos éxitos de tres lo aprueban y que la nota es la media de los tres, con cero en cada intento fallido. Identificá por separado cualquier error interno. `resumen` cuenta fallos de ejecución por caso. El adaptador debe exponer sus propias cifras por intento.

Distinguí una respuesta completa que no aprueba de una excepción. Para este ejemplo, dos aciertos y una respuesta incorrecta sí alcanzan. Una excepción sin resolver invalida el caso completo aunque los otros dos intentos acierten. Registrá cada fallo interno y propagá la excepción del caso al ejecutor para que cuente un error, cero puntos y ningún aceptado. Aplicá la misma política a todos los candidatos.

### Prueba para repetir

Con un umbral de tres puntos, pasar de 62 a 64 queda corto. Llegar a 65 es suficiente si se conserva la cantidad de aceptados y no aumentan los errores. Congelá el candidato con `congelar` y usá `confirmar` una sola vez con encargos inéditos.

> El script de base no repite por semilla. Sin ese adaptador, informá un intento por caso. Los números del ejemplo sólo prueban la regla de selección.

_Referencias del caso_  [grafos.py](<scripts/grafos.py>)

<!-- contexto-verificado:fin -->

## Ubicá la sesión antes de actuar

Revisá el último pedido, el trabajo ya guardado y las decisiones aprobadas. Si sólo te pasaron la skill, explicá para qué sirve y retomá el encargo activo si está claro. Si falta el encargo, pedí la idea o el resultado deseado. Recibir los archivos por sí solo no indica que haya que ejecutar un modelo local.

1. **Demostración experta.** Si la persona quiere trabajar primero con vos, ocupá vos el papel que luego tendrá el modelo pequeño. Trabajá en su aplicación y con su flujo habitual. Producí algo editable, inspeccionalo, recogé la devolución y registrá la corrección. En esta fase dejá fuera al modelo de destino. Una toma generada puede seguir pendiente de valoración.
2. **Generalización.** Probá la decisión en encargos distintos. Extraé reglas con una condición de uso, límites y evidencia. Separá el oficio que se quiere transferir de otras labores, como programar o calibrar el motor. Consultá [el registro de aprendizaje y los ejemplos](references/transferencia.md).
3. **Planificación y ensayos.** Prepará operadores y controles reutilizables. El planificador deriva un grafo para el pedido actual, asigna responsables y decide dónde dividir, reunir o revisar. Cada bloque recibe una tarea pequeña, la intención global y el estado verificado que le afecta. La devolución puede reabrir un bloque sin reiniciar el trabajo. Usá [el ciclo de planificación y revisión](references/ajuste.md).
4. **Transferencia y prueba.** Cuando corresponda pasar al modelo local, congelá una versión, retirate de la ejecución y medí el resultado en entradas nuevas. Si el usuario ya trae un método validado o pidió una comparación directa, arrancá en la fase pertinente y documentá lo que ya estaba resuelto.

Al retomar en otro chat, indicá la fase, la meta del usuario, el último resultado, las partes protegidas, los cambios aún sin aprobar y el próximo paso. Una instrucción de «después lo destilamos» mantiene la sesión en trabajo experto mientras se desarrolla el método.

## Cuando otro modelo deba seguir solo

Usá la [guía de transferencia](references/transferencia.md) y el [módulo de memoria](scripts/transferencia.py). El agente de preparación construye el grafo base, los operadores y las verificaciones. Cuando el material de consulta lo justifique, también crea el grafo de conocimiento, llama a un codificador local y entrega el índice y su versión. Las reglas obligatorias se ejecutan incluso si la búsqueda no las recupera.

Hacé una prueba desde un proceso nuevo, sin llamar al agente preparador. Para tareas de selección contrastá el catálogo completo, la recuperación sola y la recuperación con el modelo. Incluí un pedido sin opción válida. Para tareas de creación medí la entrega completa y su utilidad en la aplicación, además de sus partes. Si falta el codificador o cambia el banco, registrá la incompatibilidad. Conservá el grafo original y la evidencia anterior al proponer una corrección.

## De un caso a un procedimiento

1. Identificá el objetivo verificable, quién acepta el resultado y qué cuenta como fallo. Reproducí una tarea representativa con el método actual. Anotá los puntos donde hubo que intervenir. Extraé reglas que sobrevivan a un cambio de entrada. Un valor específico de ese caso pertenece al ejemplo.
2. Dibujá el grafo que efectivamente se ejecuta. Una operación recibe un dato de entrada o las salidas de sus predecesoras. Explicá qué decisiones requieren inferencia, qué calcula el software, qué comprueba un tercero y qué debe seguir decidiendo la persona. Empezá con una sola consulta cuando sea una referencia adecuada.
3. Separá desde el inicio casos para aprender y casos para confirmar. Cambiá también la estructura del problema. Agrupá variantes de un mismo original en el mismo conjunto. Fijá medidas, presupuesto por caso, criterio de mejora y número de variantes antes de probarlas. Conservá ejemplos negativos, tiempos de preparación e intervenciones.
4. Con los fallos de desarrollo proponé un cambio explicable del grafo. Si hay varias decisiones en una respuesta, probá cambiar su estructura antes de multiplicar consultas. Compará una lista con varias respuestas individuales y separá ese efecto del tamaño del contexto. Ajustá el bloque, las dependencias o el resumen compartido según el fallo. Dejá constancia de quién eligió la variante y cuáles opciones se ofrecieron. Usá [el procedimiento de ajuste](references/ajuste.md).
5. Ejecutá el mismo encargo con el original y cada variante. Conservá el orden, las instrucciones y las herramientas comparables o registrá exactamente qué más cambia. Si hay dos modelos disponibles, cruzá ambos con los mismos grafos. Si sólo hay uno, explicitá la comparación pendiente. Verificá el producto que recibe el usuario, incluidos los enlaces entre piezas.
6. Congelá la selección por modelo antes de abrir la reserva. Compará en los casos nuevos con el original y registrá todos los intentos. Si falla la mejora, conservá el control y publicá el resultado negativo en el informe del trabajo. Cuando cambies el procedimiento después de examinar la reserva, ya necesitás otra reserva para confirmarlo.

## Cómo ejecutarlo

- Para aprender el formato sin instalar un modelo, corré `python -B scripts/ejemplo.py prueba` en una carpeta en la que no exista aún `prueba`. Es una prueba determinista con lecturas de sensores. El resultado se ve en `prueba/informe.html`.
- Para construir otro adaptador, leé [el contrato de Python](references/contrato.md). El motor conserva versiones, valida el grafo y sus parámetros estructurales, rota el orden y recalcula el dictamen. El adaptador especifica las operaciones de dominio y sus restricciones.
- Para auditar, usá `python -B scripts/grafos.py verificar prueba`. Abrí `original.json`, `seleccion.json`, `reserva.json` y `decision.json`. La comprobación de coherencia interna no sustituye una reproducción independiente.

## Qué entregar

Entregá el grafo original, los cambios y su motivo, una implementación pequeña del procedimiento elegido, entradas de ejemplo sin datos sensibles, instrucciones de arranque, versiones y una prueba de aceptación ejecutada desde cero. Separá los archivos necesarios para usar el sistema del registro de investigación. Evitá incluir cachés, rutas privadas, claves, modelos binarios y datos que el destinatario no deba recibir.

En el informe distinguí el costo de encontrar el método del de aplicarlo. Separá la calidad de las entregas válidas de la tasa de entrega. Indicá quién decidió el grafo y qué hizo cada modelo. Probar el mismo procedimiento con los mismos pesos demuestra qué pudo hacer el conjunto asistido. Para atribuir retención al modelo habría que evaluar sin la ayuda externa y con entradas nuevas.

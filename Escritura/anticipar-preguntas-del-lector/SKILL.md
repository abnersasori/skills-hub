---
name: anticipar-preguntas-del-lector
description: Escritura para agentes. Preparar un traspaso técnico, una skill, instrucciones de proyecto, documentación reproducible, bitácoras y pruebas con un agente que no conozca la conversación. Detectar supuestos, versiones confundidas y contexto perdido. Usar también al revisar con lectores independientes o cuando un agente no entiende a otro. Para artículos, relatos y textos destinados a humanos, elegir escribir-para-personas.
---

# Escritura para agentes

La prueba es que el agente siguiente pueda distinguir qué está hecho, qué falta y cómo comprobarlo aunque nunca haya hablado con quien empezó. Si te pidieron un artículo o una narración para personas, usá **Escritura para humanos**. Cuando hacen falta las dos salidas, compartí las pruebas y prepará dos recorridos.

## 1. Volvé al punto donde se tomó la decisión

Reconstruí la meta y el resultado aceptable con los registros y archivos autorizados. Identificá la instalación o repositorio activo y las copias históricas. Leé sus reglas. Confirmá directorio de trabajo, entorno y dependencias. Si hay un acceso directo, revisá también sus argumentos. Antes de producir archivos, aplicá la guía local de uso de disco si existe. La memoria de la tarea vive en los datos, el código, las decisiones y las pruebas que hay que preservar.

Pedí a quien hizo el trabajo, o a quien tenga el contexto y esté autorizado, la respuesta a la duda concreta y la evidencia que la distingue de otra explicación. Buscá también el commit, parámetro, captura, prueba o registro original. Sin acceso a esa persona, anotá qué se pudo confirmar y qué falta. Nunca atribuyas a un autor algo que sólo inferiste del código. Evitá compartir transcripciones, credenciales o rutas personales que el destinatario no necesita.

## 2. Escribí desde la siguiente decisión

Dale a quien entra una primera acción útil y de bajo riesgo. Un texto breve puede bastar. Para una skill o un proyecto largo usá [el esquema de entrega y un caso trabajado](references/traspaso.md). Conservá las razones necesarias para adaptar el método a otro caso.

1. Declarar la meta, la condición de éxito y las restricciones que de verdad pidió el usuario. Distinguir preferencia, hecho comprobado y decisión provisional de implementación.
2. Distinguir lo vigente de lo histórico. Ubicar la entrada real y la prueba de referencia, con revisión o huella cuando el nombre sea ambiguo. Indicar qué información queda fuera del paquete.
3. Seguir un ejemplo completo por las etapas que cambian la decisión. Identificar quién elige y qué calcula el software, formatos, unidades, parámetros, orden y dependencias. Mostrar dónde se reanuda después de una interrupción.
4. Dar una verificación positiva y un caso engañoso que deba detectar. Decir qué se observó de verdad, qué quedó sin ejecutar y qué cambia si la comprobación falla.
5. Dejar la siguiente acción, el límite de lo que puede afirmarse y la manera de volver al estado aceptado. Mantener fuera del camino principal las explicaciones de consulta.

Leé cada paso desde el inicio sin acudir a la conversación. Una condición indispensable debe aparecer antes de la primera decisión que depende de ella. También se puede entrar desde un enlace interno. Usá [el plan de lectura](references/plan.md) si hay varias rutas.

## 3. Probá el traspaso sin darle la solución

Si hay autorización, pedí a otro agente independiente que lea sólo lo que recibirá el destinatario. Presentale la meta y un caso. Dejalo explicar qué haría, dónde se detiene y por qué. Que cite el archivo o dato que le hizo decidir. Mantené privadas tus respuestas previstas y evitá pistas. Si trabajaste sin ese lector, identificá el ensayo como revisión propia.

Guardá cada pregunta en palabras del lector. Una respuesta incorrecta dada con seguridad suele revelar más que una duda. Recuperá el antecedente, resolvé el problema en el primer punto donde surge y retirá rutas obsoletas del procedimiento activo sin borrar el registro histórico. Si falta un recurso real, nombrá la ausencia. La redacción no lo sustituye.

Para registrar dudas repetidas y decisiones equivocadas, aplicá [la prueba independiente](references/lectores.md). Para enlaces directos y resultados usá [estos tres ejemplos](references/ejemplos.md).

## 4. Cerrá el ciclo con un caso distinto

Probá la misma instrucción desde el paquete entregado, no desde una carpeta con archivos adicionales. Cambiá una entrada relevante. Confirmá que el agente detecte cuándo repetir el método y cuándo cambiar de estrategia. Verificá las rutas, comandos seguros, fuentes, unidades y archivos realmente exportados. Conservá un registro breve de la versión, las preguntas, las correcciones y la prueba que queda por hacer.

Si la estructura se entiende pero nadie ha ejecutado el procedimiento, informá exactamente eso. Un lector que parafrasea la guía demuestra comprensión. Para demostrar que el trabajo se reproduce hace falta obtener y contrastar el resultado.

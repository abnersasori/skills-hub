# Plantillas de prueba sin planificación oculta

Sustituí los corchetes por la información original. Para comparar, guardá una copia del encargo literal y los recursos disponibles. El programa puede registrar los mensajes en JSON sin mostrarle una respuesta resuelta al modelo.

## A · Control directo

> Usá [fuentes originales] y [catálogo]. Entregá [resultado] cumpliendo [requisitos], en [presupuesto]. Avisá si algo no se puede determinar.

## B · Misma tarea en partes

**Leer.** «Identificá las entradas de [fuente]. Para cada una devolvé nombre, valor, unidad y lugar de origen. Si falta un dato, indicá cuál. Todavía no propongas una solución».

**Seleccionar.** «Estos son todos los recursos disponibles [catálogo sin asignaciones]. Para cada necesidad [usos] elegí un recurso por su función. No fijes todavía los detalles de ejecución».

**Decidir.** «Ahora decidí solo [variable]. Se conocen [datos] y ya se confirmó [estado pertinente]. Las posibilidades son [dominio completo]. Devolvé una elección».

**Comprobar.** «Verificá [salida real] frente a [criterios]. Para cada fallo entregá la evidencia, la unidad y la decisión que requiere revisión». Una afirmación del modelo por sí sola no acredita que el archivo cumpla.

## C · Mismo texto con restricciones

Repetí el paso de decisión con las mismas posibilidades visibles. Con un formato de salida restringido, cambiá únicamente la lista de valores admitidos. Si la interfaz solo permite texto, indicá que también cambió el mensaje. Verificá siempre la respuesta recibida con las reglas del dominio.

En una comparación por paso, congelá el mismo historial antes de las dos solicitudes. En una comparación de principio a fin, permití que cada rama construya su propia historia. Informá ambas por separado.

## Ejemplo transferible

Una foto de producto, una entrevista y una demostración necesitan reservar una sala cada una. La entrevista exige silencio y la demostración necesita una mesa. Aun cuando la sala silenciosa esté libre, usarla para la fotografía puede dejar sin solución la entrevista. El archivo de ejemplo describe capacidades y recursos aptos, sin una asignación resuelta. El selector comprueba si se puede terminar antes de permitir una elección.

## Acta mínima

| Concepto | Qué registrar |
|---|---|
| Procedencia | Fuentes intactas, modelo y versión, parámetros, semilla, recursos y límite |
| Ayudas | Prompts escritos, reglas, catálogo, restricciones de salida, correcciones y su autor |
| Resultado | Decisiones correctas, entregable válido, fallos y criterio de calidad |
| Coste | Tiempo completo, tiempo adicional, carga, consultas y trabajo reutilizado |
| Verificación | Método, versión, caso original, repetición y artefactos |
| Diferencia | 100 × (fracción asistida − fracción de control) en puntos porcentuales |

Una selección válida por construcción acredita el funcionamiento del selector. Para medir al modelo, retirale la restricción en un control y conservá la pregunta.

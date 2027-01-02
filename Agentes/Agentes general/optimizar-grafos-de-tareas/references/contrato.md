# Adaptador de una tarea

Tomá el [ejemplo de sensores](../scripts/ejemplo.py) y sustituí únicamente lo específico de tu problema. Requiere Python 3.10 o posterior. El motor acepta datos JSON y funciones de Python escritas y revisadas para el proyecto. No ejecuta texto incluido en el grafo.

## Entradas y contrato

El grafo usa `id`, `nodos` y `salida`. Cada nodo declara `op`, `dep` como lista ordenada de identificadores y `p` como diccionario de parámetros JSON. Los identificadores usan letras ASCII, números, puntos, guiones y guiones bajos. Los valores deben ser finitos. En un archivo de grafo, Python recibe el objeto ya leído por `grafos.leer`. El chequeo estructural detecta ciclos y nodos que no contribuyen a la entrega. El adaptador valida unidades, rangos, tipos y límites propios del oficio.

```json
{"id":"propuesta","salida":"producto","nodos":{
  "lectura":{"op":"segmentar","dep":[],"p":{"ancho":4}},
  "producto":{"op":"resolver","dep":["lectura"],"p":{}}
}}
```

Un caso tiene un `id` único, una `entrada` y los campos reservados al evaluador. Si hay archivos, usá identificadores relativos y huellas del contenido. Cada operación recibe `(entradas, parametros, contexto)`. En la raíz se pasa una lista con la entrada del caso. En los demás nodos, una lista con los resultados de los predecesores en el orden declarado. La clave de corrección queda fuera de las entradas del modelo. Aislá el evaluador además del proceso si el modelo tiene acceso a herramientas o al sistema de archivos.

El verificador recibe `(salida, caso)` y devuelve `dict(ok=..., puntos=...)`, con un booleano de aceptación completa y una nota entre 0 y 100. Puede incluir diagnósticos en JSON. No guardes datos privados en los diagnósticos. Un error de integración o agotamiento del presupuesto se cuenta como fallo y recibe cero. Un verificador defectuoso exige corregir y repetir el ensayo como otra versión.

## Conectar un modelo

`servicio(nombre)` devuelve un gestor de contexto que entrega la función `pedir(datos, segundos_restantes)`. Esta función devuelve un diccionario con `respuesta` y, cuando estén disponibles, los recuentos `entrada` y `salida` en tokens. Usá `contexto.consulta(datos)` dentro del nodo. Configurá en el proveedor el plazo de cada llamada, su tope de salida y el aislamiento de conversaciones. Si el servicio conserva memoria de caso en caso, reinicializala o declaralo. Cuando no haya modelo, el ejemplo usa `nullcontext(None)`.

El tiempo de caso incluye el verificador y excluye la carga del modelo. Las llamadas y el tiempo se controlan al entrar y salir. El tope opcional de tokens se comprueba después de cada respuesta. El motor por sí solo no interrumpe código arbitrario ni garantiza un techo de gasto. Usá un proceso con timeout y límites del servicio si el presupuesto es estricto. Una consulta fallida sigue consumiendo un intento. Para evitar efectos externos, hacé las pruebas sobre datos sin acciones reales. La entrega a usuarios o la publicación del producto son pasos separados.

## Secuencia

1. Llamá a `registrar` con una carpeta nueva. Guardá fuera del directorio de trabajo la huella que devuelve. Documentá versiones, hipótesis, política y criterios de evaluación antes de la primera medición. Los casos de desarrollo y reserva se identifican por sus huellas.
2. Usá `desarrollar` sobre el original. El agente estudia exclusivamente sus resultados de desarrollo y propone variantes. Para cada una, llamá a `registrar_variante(raiz, h, grafo, motivo)`. Escribí el autor y la causa juntos en el texto de `motivo`. Nunca pases la reserva al agente encargado de proponer. Si la referencia ya funciona y no hay una variante justificada, omití este registro. La selección conservará el original.
3. Llamá a `congelar` con desarrollo. La segunda medición del original sirve de control bajo el mismo orden rotativo. Conservá la huella de selección. El criterio prioriza casos completos, luego nota media y luego menos llamadas entre las variantes aptas.
4. Llamá una sola vez a `confirmar` con la reserva. Cada modelo ejecuta el original y la unión de las variantes elegidas. Sólo la selección previa por modelo decide el resultado primario. Si no hay candidato, la reserva mide el original y se informa la ausencia de contraste.
5. Usá `revisar` y `informe.informe(ruta)` para comprobar agregados y crear el HTML offline. Las huellas sirven para rastrear cambios accidentales. No son un sello de tiempo ni una certificación externa.
6. Extraé el grafo recomendado por modelo desde `original.json` o el campo `grafo` del candidato. Probá `grafos.correr(grafo, caso, operaciones, verificar, motor_abierto, limites)` en una instalación limpia. El resultado de auditoría guarda huellas de las salidas. Si hace falta entregar un archivo real, el último operador debe producirlo en una ruta exclusiva y el verificador debe leerlo. Evitá reutilizar archivos de otra ejecución.

## Ejecución y comprobaciones

```text
python -B scripts/ejemplo.py muestra
python -B scripts/grafos.py validar muestra/original.json
python -B scripts/grafos.py verificar muestra
python -B scripts/informe.py muestra
```

El ejemplo de sensores ofrece dos alternativas preprogramadas. Permite comprobar un fallo en la unión entre bloques sin atribuir ninguna decisión a un modelo. Para emplear otros operadores, importá el motor desde el directorio de la skill o copiá sus scripts junto al adaptador. El motor no depende de Furniture, Qwen ni servicios externos.

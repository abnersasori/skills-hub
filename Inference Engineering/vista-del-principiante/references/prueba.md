# Desde una vista hasta una nueva pregunta

Si solo recibiste el archivo principal, podés hacer la revisión de forma manual. Conservá por separado la consigna, la clave y lo que efectivamente se observó.

Con las tres carpetas juntas, abrí una terminal en la que contiene las tres. Estos ejemplos usan Python 3.11 o posterior y PowerShell. Funcionan sin conexión, sin instalar paquetes y sin guardar la respuesta de nadie. La salida es texto JSON.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$plan = python -I -B -X utf8 ./graph-rag-sistemas/scripts/inferir.py --caso circuito --vista
$plan | python -I -B -X utf8 ./vista-del-principiante/scripts/prueba.py
$plan | python -I -B -X utf8 ./vista-del-principiante/scripts/prueba.py --modo revision
$plan | python -I -B -X utf8 ./vista-del-principiante/scripts/prueba.py --modo devolver --lugar instrumento --duda "¿De cuál de los dos ramales sale esa lectura?" --tipo vista
```

En la vitrina local anteponé `./Graph RAG/` al directorio de la primera skill y poné entre comillas la ruta con espacios. En el ZIP las tres carpetas están en el mismo nivel.

- **Alumno.** Acompañá la consigna con la vista correspondiente. La salida pública omite los hechos internos, nombres de escenas, referencias, preguntas resueltas y claves. Si el caso es nuevo, adaptá la consigna genérica al vocabulario de quien aprende sin sugerir la solución.
- **Revisión.** Reservá esta ficha para quien crea el material. Compará lo que dice el grafo con lo que efectivamente se ve. La ficha distingue observaciones de la escena, pruebas del conocimiento y comprensión del alumno. Nunca acredita por sí sola un aprendizaje.
- **Devolución.** Elegí el identificador de una vista que figure en la ficha. Si falta una fuente o hay contradicción, usá `--tipo evidencia`. Si el dato existe pero el vínculo no se ve, usá `--tipo vista`. Si la barrera es lenguaje, orientación o dificultad de manejo, usá `--tipo acceso`. El resultado es una propuesta local. Revisala antes de incorporarla a un grafo. Eliminá nombres y datos personales.

Al volver, compará la misma versión, el mismo estado y la misma tarea primero. Probá después una variante diferente que conserve la relación importante. Para una evaluación con personas, recogé solo lo imprescindible y con permiso. Si hacés una revisión del autor, evitá atribuirle una respuesta a un alumno imaginario.

En la prueba de la maqueta de clasificación, una especificación de programación empezaba por explicar la solución y después pedía una predicción en pantalla. Esa apertura funciona como nota de producción. Si se reproduce al principio como locución, la prueba de predicción pierde su valor. Mostrá primero la consigna y reservá el desenlace para después de que la persona se pronuncie.

## Cuándo dejar de preguntar

Si dos explicaciones siguen siendo compatibles con todo lo que se ve, buscá el dato que las distingue. Cuando la duda ya se hizo y faltan los mismos elementos, anotá un solo pendiente con la observación que lo desbloquearía. Si el conocimiento ya está respaldado, corregí la representación o el acceso antes de ampliar la base. Mantené la inferencia y la comprobación de aprendizaje como resultados separados.


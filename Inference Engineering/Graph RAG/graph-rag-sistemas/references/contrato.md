# De dos preguntas a un resultado comprobable

El agente decide qué necesita investigar. El grafo conserva las conexiones, las condiciones y las fuentes. El buscador sugiere por dónde empezar. El evaluador determina qué proposiciones se sostienen con los datos del ejemplo. El componente de realidad aumentada puede usar ese resultado para enseñar en qué parte sucede.

## Prueba sin instalaciones adicionales

Con Python 3.11 o posterior, abrí la carpeta de la skill. Estos ejemplos usan solo la biblioteca estándar y se pueden ejecutar con la red desconectada.

```powershell
python -I -B -X utf8 scripts/inferir.py --listar
python -I -B -X utf8 scripts/inferir.py --caso bypass
python -I -B -X utf8 scripts/inferir.py --caso bypass --meta caudal
python -I -B -X utf8 scripts/inferir.py --caso circuito --breve
python -I -B -X utf8 scripts/inferir.py --caso circuito --escenario con_caudal --breve
python -I -B -X utf8 scripts/inferir.py --caso circuito --escenario cero --breve
python -I -B -X utf8 scripts/inferir.py --caso circuito --escenario discrepancia --breve
python -I -B -X utf8 scripts/inferir.py --caso reservas --meta reserva intento entrega
```

### Qué debería cambiar

| Caso | Primera pregunta | Segunda pregunta | Comprobación |
|---|---|---|---|
| Arteria | ¿Ya estaba ese vaso? | ¿Cómo sigue conectado? | La respuesta a la primera se reutiliza al justificar la entrada de la segunda. El caudal de una persona sigue sin determinar. |
| Bomba | ¿Qué significa la luz? | ¿Está circulando agua? | La orden se mantiene en los cuatro ensayos. El caudal queda pendiente, se respalda, se refuta o aparece una discrepancia según el registro. |
| Reservas | ¿Se guardó la reserva 82? | ¿Llegó su correo? | El agente sigue e42 hasta m70. Que m71 haya llegado carece de valor probatorio para m70. Un intento vencido tampoco demuestra un fallo definitivo. |

En Anatomy Astra, `bypass trayecto 6` y `bypass trayecto 7` ubican la arteria original. Las frases 13, 16 y 18 muestran qué permanece unido, dónde llega el otro extremo y cómo queda la comunicación. En `bypass sensor`, la tercera frase presenta la sonda. La anatomía general tiene respaldo en [NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK507836/) y la conexión del injerto en [Cleveland Clinic, p. 12](https://my.clevelandclinic.org/departments/heart/medical-professionals/~/-/scassets/40edcbce88a94a968cf2c4d49510671c.ashx#page=12). La aplicación muestra una variante. Esos documentos no miden el caudal de un individuo. Los casos de software y refrigeración son sintéticos.

## Qué hace el agente cuando falta algo

1. Ubicá el punto observado y la pregunta en palabras del usuario. Buscá qué se explicó antes y después. Si aparece un objeto sin origen visible, convertí esa omisión en una pregunta de identidad y otra de conexión.
2. Recuperá por significado la pregunta más cercana. Contrastá el lugar, la versión y el momento con el material original. Si cambiaron, iniciá otra rama de consulta. Una pregunta genérica no autoriza mezclar dos fuentes.
3. Si una condición carece de soporte, buscá en el registro o documento que pueda distinguir las alternativas. Después de encontrarlo, volvé a evaluar la condición y la pregunta que dependía de ella. Si el documento no existe, indicá el dato concreto que falta y el cambio que permitiría verificar.
4. Guardá como propuesta cualquier relación nueva. Para reutilizarla como hecho hace falta registrar su fuente, el alcance y una prueba que permita revisarla. Si ya existía, indicá la escena o el registro exacto. Evitá duplicar material.

El evaluador incluido usa encadenamiento hacia atrás. Una pregunta activa solo las dependencias necesarias de sus reglas, en el contexto seleccionado. Si dos ramas necesitan la misma proposición, su resultado se reutiliza. La salida muestra un registro comprobable de premisas y fuentes. Las nuevas preguntas y la lectura de documentos no estructurados corresponden al agente.

### Cómo aportar un caso propio

Tomá [casos.json](casos.json) como referencia y creá un archivo propio. Probá primero `python -I -B -X utf8 scripts/inferir.py --archivo mi_caso.json --caso mi_sistema`. El lector no requiere que se llame «circuito».

- `ambito` delimita la entidad, la versión y el instante. `alcance` explica si se trata de una medición, un caso sintético o una reconstrucción.
- `preguntas` contiene las metas. `nodos` guarda para cada identificador la pregunta comprobable, la afirmación `si` y, si corresponde, su contradicción explícita `no`. Una redacción disponible no cuenta como hecho.
- `hechos` y cada lista de `escenarios` aportan parejas de proposición y fuente. Un tercer campo opcional permite declarar un ámbito distinto para que el lector excluya el registro. Una clave con `!` señala una negación explícita. El silencio de una fuente deja la pregunta pendiente.
- `reglas` contiene premisas `si` que deben cumplirse juntas, una conclusión `entonces` y su `fuente`. Las reglas alternativas se declaran por separado. Documentá por qué la implicación es válida. El programa comprueba la estructura y la consecuencia, sin validar por sí mismo el contenido de un estudio.
- Distinguí los enlaces de navegación de las reglas de prueba. Un recorrido puede volver al inicio. Si una regla se requiere a sí misma en el mismo instante, el evaluador la rechaza. Representá la realimentación con un estado previo explícito.

### Búsqueda con embeddings

El índice SQLite incluido almacena un vector E5 cuantizado de 384 dimensiones por pregunta y las condiciones de cada regla. Se consulta por similitud coseno dentro del caso elegido. `--desde` reutiliza un vector existente. Su primera coincidencia suele ser la propia pregunta. Esta comprobación prueba la recuperación del índice, no la comprensión de una frase nueva.

```powershell
python -I -B -X utf8 scripts/recuperar.py --verificar
python -I -B -X utf8 scripts/recuperar.py --caso reservas --desde entrega
```

Para texto nuevo se necesita la misma revisión de E5 que produjo los vectores. La carpeta del proyecto Anatomy Astra ya incluye ese motor. El paquete de la skill omite los pesos. Desde la carpeta de la skill, en el equipo con la solución instalada, usá

```powershell
$motor = Join-Path $HOME 'Documents/Anatomy Astra/Coordinacion/motor/python.exe'
& $motor -I -B -X utf8 scripts/recuperar.py --caso bypass --texto "¿Cómo llega la sangre si movieron ese vaso?"
& $motor -I -B -X utf8 scripts/recuperar.py --archivo mi_caso.json --crear nuevo.sqlite3
& $motor -I -B -X utf8 scripts/recuperar.py --archivo mi_caso.json --indice nuevo.sqlite3 --caso mi_sistema --texto "Mi duda"
```

En otra instalación se puede indicar `--modelo` con el directorio compatible. [El lector](../scripts/recuperar.py) comprueba el tokenizador y los pesos locales. Para cambiar de modelo, regenerá el índice con el codificador elegido y su propia revisión. Las comparaciones sobre textos libres devuelven propuestas. Revisá la pregunta elegida antes de atribuir su resultado a la pregunta original. No hay un umbral universal de similitud.

### Una prueba para no confundir una condición con el resultado

Al preguntar «¿Recibió el cliente el correo de su reserva?», el índice de ejemplo situó primero el seguimiento y después la entrega. La bitácora permite saber qué mensaje rastrear. La entrega sigue pendiente. Por eso el lector comprueba por separado las preguntas candidatas y muestra si una es requisito de otra. Antes de responder, elegí la proposición que realmente pidió el usuario y comprobá su estado. Si ninguna coincide, mantené abierta la duda.

## Entregar la conexión a realidad aumentada

Usá [el contrato de visualización](visualizacion.md) cuando el alumno necesite ver dónde se produce el cambio y qué se puede medir. El mismo caso permite cambiar la evidencia sin cambiar la cámara ni inventar otra pieza.


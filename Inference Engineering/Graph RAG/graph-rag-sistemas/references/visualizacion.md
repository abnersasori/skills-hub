# Cómo mostrar una conexión entre sistemas

El autor de Anatomy Astra propuso seguir la misma pieza antes, durante y después de un cambio. Graph RAG busca lo que se conoce de esa unión. Conexión entre sistemas y realidad aumentada la sitúa, muestra el cambio y permite leer la señal que lo pondría a prueba.

## Del grafo a la escena

Usá **Graph RAG · Inferencia recursiva** para producir el contrato `vista-de-sistema/1`. Usá **Conexión entre sistemas y realidad aumentada** para interpretarlo en un visor. Si una pieza aparece sin origen, si el instrumento mide otra variable o si nadie sabe qué observar al volver, devolvé ese hallazgo al investigador como una nueva pregunta con su ancla. Una relación escrita se vuelve comprobable cuando el estudiante puede señalar sus dos extremos y reconocer qué cambia entre ellos.

Desde la carpeta `graph-rag-sistemas`, consultá alguno de estos planes. Para preparar uno nuevo, tomá `references/vistas.json` como referencia y proporcioná tus propios archivos mediante `--archivo` y `--mapa`.

```powershell
python -I -B -X utf8 scripts/inferir.py --caso bypass --vista
python -I -B -X utf8 scripts/inferir.py --caso circuito --vista
python -I -B -X utf8 scripts/inferir.py --caso circuito --escenario con_caudal --vista
python -I -B -X utf8 scripts/inferir.py --caso reservas --vista
```

La salida JSON describe la vista que debe revisar el autor. Leerla no inicia un programa ni modifica una escena.

| Campo | Cómo se ve en el modelo | Cuándo devolver una duda |
|---|---|---|
| `ambito`, `identidad`, `inicio` | Ubicá la misma pieza en el conjunto. Mostrá sus vecinos y un punto estable. | La versión, orientación o entidad cambió sin avisar. |
| `puertos` | Señalá origen, canal y receptor. Distinguí la variable que viaja y su unidad. | Se confundió una orden con una medición, o una medida local con el estado del conjunto. |
| `vistas` | Conservá el entorno al acercarte. Pasá de la pieza al interior y al instrumento. Cotejá el resultado de cada plano con sus referencias. | Una pieza parece flotar o el instrumento corresponde a otro sitio. |
| `senal`, `representacion` | Reservá el movimiento y el valor cuantitativo para lo respaldado. Rotulá la simulación. Mostrá qué queda pendiente. | La pantalla parece confirmar algo que las fuentes no establecen. |
| `comparar`, `volver_a` | Pausá en el mismo instante, cambiá una condición, compará y regresá a la escena inicial. | Cambiaron a la vez la causa, el reloj o el encuadre. |

### Del vaso a la sonda

En Anatomy Astra, empezá por `bypass trayecto 6`. Seguimos una arteria desde la pared del tórax. En la frase 13 reconocemos qué extremo conserva el origen. Las frases 16 a 18 muestran la relación con el estrechamiento y la conexión con la otra arteria. En `bypass sensor`, la tercera frase sitúa la sonda que rodea el injerto. Compará la sexta frase con la señal y su unidad. Es posible reconocer el recorrido mientras el caudal de una persona sigue sin conocerse.

Desde la incisión, otra forma de ver la relación es abrir `bypass 09:10.144`. Pausá y abrí F4 con el campo vacío. Elegí la fila 4 para estudiar el borde del esternón. Al llegar, repetí la operación con la fila 3 para localizar las arterias de la pared. La fila 2 de la nueva vista lleva al origen del vaso. Comprobá los títulos al avanzar, porque las preguntas dependen del instante.

### Del controlador a la tubería

En el ejemplo del circuito, el cable lleva una orden y el tubo conduce agua. En el caso base solo se puede iluminar la orden. El modelo señala dónde quedaría FT-7 y qué lectura falta. En `con_caudal` aparece una medición sintética de 2,4 L/min. En `cero` se registra 0,0 L/min. En `discrepancia` se ven los dos registros incompatibles. La pieza, el reloj y la posición del sensor siguen siendo los mismos. Esa diferencia explica por qué una orden no demuestra el movimiento del agua.

### Prueba de regreso

La tercera skill, **Vista del principiante**, puede tomar la salida de `--vista` y separar la consigna del alumno, la clave de revisión y una duda con su ubicación. El último resultado, `duda-de-vista/1`, vuelve a quien puede resolverlo. Conserva el ámbito, el estado de la escena, la identidad y el punto de regreso. Es una propuesta local. Revisá la evidencia antes de publicar cualquier relación nueva. Sin el asistente, hacé la siguiente prueba a mano.

Quitá la narración. Pedile al alumno que señale qué elemento entrega algo, cuál lo recibe y en qué sitio se comprobaría el resultado. Si solo reconoce el nombre, registrá la conexión que todavía no pudo seguir. Devolvé al grafo la pregunta y el punto de partida. Evitá marcarla como resuelta hasta comprobar el recorrido.


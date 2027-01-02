# Un estado compartido por el modelo, la imagen, el grafo y la pregunta

## Punto de partida

Una duda real puede revelar una conexión ausente. Si una persona pregunta de dónde salió el tubo, la siguiente revisión debe mostrar el conducto antes de moverlo, dónde recibe sangre, qué lo sostiene y qué cambia. Si después duda del lado, conservá dos referencias anatómicas y explicá desde dónde observa. Registrá cada duda como hipótesis de mejora. No grabes una atribución médica o anatómica en el grafo solo porque alguien la sugirió.

## Ejemplo de contrato para una nueva vista

Este es un ejemplo de integración para desarrolladores. Los campos siguientes forman una interfaz propuesta. La edición 07 usa las estructuras y los ficheros nativos descritos en [la implementación](reconstruir-en-unreal.md). No envíes este JSON directamente a la interfaz de la aplicación.

~~~json
{
  "id": "corazon.bypass.pared.22",
  "revision": "07",
  "comando": "bypass pared 22",
  "pregunta": "¿Por dónde llega ahora la sangre al tramo que sigue a la placa?",
  "paciente": {"sistema": "atlas_local", "unidad": "cm", "x_positivo": "izquierda", "y_positivo": "anterior", "z_positivo": "superior"},
  "estructura": {
    "id": 893, "lado": "izquierdo", "proximal": 1291, "distal_en_esta_fase": 1081,
    "apoyo_previo": ["pared profunda", "fascia"], "vecinos": [506, 565, 556],
    "control_contralateral": [1329, 884],
    "ancla_proximal_cm": [4.016, 0.212, 57.2],
    "eje_destino": {"pieza": 1081, "lesion_s_cm": 5.275, "union_s_cm": 7.2}
  },
  "fase": "union_representada",
  "tiempo": {"fps": 24, "pared": [6885, 7218], "completa": [31184, 31517], "fin_exclusivo": true},
  "visores": [
    {"papel": "detalle", "tipo": "corte_virtual", "marca": "comunicacion"},
    {"papel": "ubicacion", "tipo": "frontal_oblicua", "giro_grados": -72, "marca": "raiz"}
  ],
  "evidencia": {"clase": "reconstruccion_docente", "muestra_clinica_registrada": false, "flujo_medido_ml_min": null},
  "retorno": {"conservar": ["escena", "frase", "fase", "tiempo", "pausa", "camara", "seleccion"]},
  "enlaces": [{"relacion": "nace_en", "vista": 14}, {"relacion": "se_moviliza", "vista": 18}, {"relacion": "se_une", "vista": 21}, {"relacion": "contrastaria_con", "comando": "bypass sensor"}]
}
~~~

Un campo desconocido se guarda como desconocido. Cero es una medición posible y requiere procedencia. La presencia de la rama, el lado, el flujo y la función global son afirmaciones distintas. Asignales fuentes y pruebas separadas.

## Orden de cálculo y navegación

| Etapa | Qué recibe | Qué publica | Qué comprobar |
|---|---|---|---|
| Tiempo | Capítulo, cuadro, velocidad, pausa, punto de retorno | `n`, progreso, reloj de latido y fase | Al pausar no cambian cámara, anatomía ni lecturas |
| Anatomía | Catálogo, identidad, versión y matriz de ejes | Secciones, lados, vecinos y puntos de apoyo | La raíz 893 y la contralateral conservan etiquetas distintas |
| Estado | Trayecto, exposición, unión, pulso | Coordenadas actuales para geometría y rótulos | La punta solo está unida en el estado que lo declara |
| Función | Condiciones del modelo y unidades | Variables simuladas o dato ausente con explicación | Las partículas de color no cuentan como una medición |
| Instrumento | Tipo de sensor, lugar, orientación, adquisición o función de transferencia | Señal con instante, unidades y clase de evidencia | El trazado corresponde al elemento visible y a la misma fase |
| Cámara y lectura | Coordenadas, vista, referencias, fase e imagen independiente | Proyección, guías y límite de lo observable | Una cámara refleja el cambio de observador sin cambiar la etiqueta de lado |
| Conocimiento | Pregunta, ancla, mecanismo, fuente y comando | Enlaces navegables y sugerencias por similitud | La cita permite abrir la escena correcta y volver |

Calculá en orden dentro de cada instante. Si una señal cambia una entrada del controlador, registrá el resultado como estado del instante siguiente. Guardá semilla, variables de estado y tiempo para volver al instante previo. Los enlaces de lectura sí pueden formar ciclos. Una ruta de navegación no es una relación causal.

## Cómo contestar una duda y detectar una explicación que falta

1. Recuperá el referente visible. «Esto» puede señalar el vaso de una ampliación, un vaso del recuadro o una marca de la fotografía. Identificá edición, cuadro y panel. Si hay dos interpretaciones y falta evidencia, explicá cuál es la diferencia y qué dato la resolvería.
2. Ubicá el dato por ID y tiempo. Buscá por embeddings los criterios y escenas cercanas si el usuario formula una pregunta libre. Conservá el archivo y la línea de la cita. Ordená por correspondencia con el objeto, la fase y el tipo de evidencia. Una frase muy similar puede responder otra pregunta.
3. Expandí una relación cada vez. Desde el injerto buscá «nace en», «descansa sobre», «queda unido a», «se ve mediante» y «se mide con». En una nueva lección añadí «qué falla», «qué intervención modifica qué variable», «qué efecto se espera», «cuándo observarlo» y «qué otra causa daría un resultado parecido». No inventes el efecto de un medicamento para completar una ruta.
4. Verificá el destino en el programa o en la evidencia portable. Si responde, devolvé el comando y la explicación en lenguaje de principiante. Si falta el apoyo, una escala, el origen o una observación, creá una pregunta pendiente con el detalle ausente. Detenete al repetir un ID de pregunta y estado, cuando la evidencia sea suficiente o al agotar el presupuesto de búsqueda. Registrar una hipótesis no la convierte en hecho.
5. Validá el nuevo vínculo en ambos sentidos. Probá desde la pregunta hasta la vista y desde la vista hasta la fuente. Repetí con una expresión que no usaron para indexar y un control negativo. Revisá errores y recalculá únicamente los pasajes cuyo texto o modelo haya cambiado.
6. Si hay cambios de patología, de fármaco o de sensor, mantené órgano, reloj y sitio de interés. Ajustá únicamente las capas pertinentes y ofrecé un regreso al caso base. Las conexiones a fisiología, física y química aparecen cuando permiten entender la acción local. Conservá una sola ventana y una pregunta central.

### Preguntas de control para este caso

- **¿Era una vena o un tubo introducido?** Empezá por las vistas 2 y 4, seguí con 14, 18 y 22. Recuperá la posición previa de la mamaria y compará el vaso vecino. Otra técnica de bypass puede usar otro conducto.
- **¿Por qué al abrir el pecho hay sangrado aunque las dos arterias sigan a los lados?** Mostrá 9, 10, 11 y 12. Relacioná el borde señalado con la ampliación de sus pequeños vasos. Cambiá a la piel para comparar. El origen de la pérdida y el volumen visible en el campo deben quedar separados. No afirmes que la grasa cierra el vaso ni que el corte central elimina el riesgo.
- **¿Pasa suficiente sangre por el puente?** En 22 se ve una vía. Abrí el sensor y la comparación de las dos entradas. En el modelo de una región sin otras ramas y sin acumulación, el flujo regional medio coincide con la suma **con signo** del injerto y la vía nativa sobre el mismo intervalo. Volvé al control, variá una sola entrada y volvé a medir. Explicá qué no se puede inferir del flujo aislado.
- **¿Qué ocurre fuera de esa región?** Separá la posibilidad de un problema local del estado del bombeo cardíaco. Antes de enlazar con pulmón o riñón, pedí los datos de función global, presiones y tiempos que requiere el modelo. Presentá el límite si el programa carece de esa relación. La demostración es educativa y no guía tratamiento individual.

## Prueba de transferencia sin la conversación

Entregá el ZIP entero y una sola pregunta. El agente evaluado debe disponer del material que recibiría un usuario nuevo. No le entregues la solución esperada en el mensaje de prueba.

> Usá la skill que te paso. En Del tórax al corazón, a 21:44, ¿qué es el conducto fino del recuadro? Me pareció que antes estaba del otro lado. Mostrame cómo comprobarlo sin conocer el programa.

> Reproducí con el paquete lo necesario para comprobar que el injerto conserva la entrada y que la punta puede seguir el latido. Entregá dos estados comparables, una prueba que deba fallar y los límites de la reproducción.

> Otra persona quiere estudiar una sonda y una imagen obtenida desde el interior de un órgano. Diseñá cómo se relacionan la posición del instrumento, el corte, la señal y el regreso al caso de referencia sin mezclar muestras.

### Qué exigir al revisar el resultado

- Identidad, lado, arteria de origen, tejido vecino, punto de destino y placa. La respuesta explica el cambio de cámara y distingue la posición en el recuadro de la posición del paciente.
- Una ruta verificable con tiempos y comandos reales. Cualquier diferencia de montaje queda identificada. En 21:44 de la edición completa, corresponde la vista 22. Es el cuadro 31.296 y equivale al cuadro 6.997, **04:51.542**, de la clase corta.
- Al menos dos estados numéricos con raíz fija y desplazamiento de la unión. Una avería introducida deliberadamente debe detectarse sobre una copia en memoria. Debe quedar claro si se comprobó Python, el código fuente o la aplicación compilada.
- Clasificación correcta de la evidencia y su procedencia. El nombre de un estudio, la figura o el dato del atlas deben poder comprobarse. No aceptar como medición clínica una interpolación, una comparación visual o una similitud semántica.
- Para otra región, exigir referencias espaciales propias, aparato y acción visibles, una incertidumbre comprobable y retorno al mismo instante. Rechazar la transferencia si solo cambiaron los nombres de los vasos.
- En los ensayos editoriales conservá una lista de los criterios que fallaron, el cambio aplicado y la repetición de la prueba. Un resultado correcto en estos casos no garantiza que todo modelo o agente reproduzca la aplicación completa.


## Qué pudieron hacer otros agentes con el paquete

Se probó una versión candidata del ZIP en tres conversaciones sin el historial del proyecto, cada una con una pregunta diferente. El objetivo fue descubrir explicaciones ausentes. La prueba no mide el rendimiento de todos los asistentes ni reemplaza una prueba con estudiantes.

| Encargo | Resultado observado | Mejora incorporada después |
|---|---|---|
| Interpretar un recorte a 21:48.500 | Identificó la mamaria izquierda y el giro. Recuperó el cuadro 31.404 de la película y el 7.105 de la clase a 04:56.042. | Si se omite la edición, el lector presenta las opciones antes del resultado heredado. |
| Portar el trayecto a C++ | Compiló y ejecutó un consumidor C++17 de tres estados y los comparó con las fórmulas del archivo nativo usando adaptadores mínimos. Contrastó 18.897 vértices y 37.766 triángulos. | Se añadió una prueba contra el desplazamiento del empalme superior y otra contra la separación entre la curva y la malla 1081. |
| Encontrar una explicación sobre el sangrado con los dos vasos grandes conservados | Recuperó el recorrido 9 a 12, el detalle óseo en 15:28.125 y el contraste con la primera gota de piel. | Se separaron las dos rutas en la entrada de la skill y se agregó la imagen de la gasa ya retirada. |

En la comparación de dos estados unidos con apertura 1, la punta se desplazó 1,9293 mm entre pulso 0,20 y 0,85. La entrada y el empalme superior conservaron su posición. El valor es una propiedad de este ejemplo digital. Al comprobar una nueva versión repetí la comparación usando sus fuentes e indicá cualquier cambio de geometría.

La prueba final se ejecuta con `python -I -B -X utf8 scripts/ensayo.py`. Revisa la integridad de los archivos del paquete, los 21 estados y los cortes de las dos películas. Debe rechazar 16 alteraciones en memoria. Para verificar el grafo usá `python -I -B -X utf8 scripts/consultar.py --verificar`. Para comprobar las películas originales pasá su carpeta a `scripts/recorrido.py --verificar --videos "ruta"`. Las comprobaciones de geometría y consulta se pueden repetir aunque falten las películas.
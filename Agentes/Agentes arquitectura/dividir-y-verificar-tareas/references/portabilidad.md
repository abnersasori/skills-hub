# Grafo de vivienda en otra computadora

La [distribución local](file:///@BODY_DESIGN_ASTRA_ROOT@ incluye Qwen 3.5 2B Q8_0, el servidor de CPU, Python, OCR, los programas de la vivienda, el grafo inicial, los recursos gráficos y dos plantas sin muebles. No hace falta un agente externo. Copiá el ZIP y extraé la carpeta completa a una ruta local corta y escribible de Linux x86-64 con glibc o Windows x86-64. Abrí `Empezar.html`. Verificá el ejemplo antes de cambiar de plano.

## Modos compatibles

- **Qwen decide los criterios abiertos.** En Linux usá `bash iniciar.sh`. En Windows abrí `Iniciar.cmd`. Corresponde al panel Grafo de diseño con la lectura desactivada. Se pueden imponer parámetros explícitos con la opción `--parametros`.
- **El lector conserva preferencias expresas.** En Linux usá `bash con-pedido.sh`. En Windows abrí `ConPedido.cmd`. Equivale a marcar **Respetar criterios del texto**. La opción `--ver` enseña los criterios sin arrancar Qwen. Para verificar el programa base sin pedirle una respuesta al modelo, usá `bash iniciar.sh --diagnostico` o `Diagnostico.cmd`.

El procedimiento admite un PNG ortogonal con las siete zonas, los nombres, los giros y las cotas en mm de los ejemplos. El usuario entrega la planta y hasta 670 caracteres de texto. Puede variar la distribución y las dimensiones. El catálogo y las formas están definidos por el programa. Qwen recibe hasta 60 consultas breves, cada una con una ventana de 2.048 tokens. La sesión tiene 600 segundos de trabajo más la preparación.

## Contrato de dirección

El lector es una función de texto sin acceso a planos o posiciones. Ejemplos admitidos son «Priorizá la privacidad», «Paleta clara», «Luz de tarde», «Dedicá más tiempo al comedor» y «Reservá 90 segundos». Una pregunta, una negación o un conflicto pueden dejar un campo sin determinar. La interpretación no cubre todas las expresiones de lenguaje natural. Si una preferencia es decisiva, comprobá su lectura o fijala en el panel. Los campos restantes se ofrecen al modelo. Nunca atribuyas al modelo una prioridad que ya iba fijada en el pedido o en una receta.

El orden de los nodos es acíclico. El programa combina los pesos de la casa con los del ambiente y limita el conjunto de alternativas. La iluminación y los materiales se guardan en una variante. Los pesos de preferencia son coeficientes de la aplicación. No se reentrena la red neuronal.

## Cómo evaluar otra computadora

1. Copiá el mismo ZIP y verificá [su huella](file:///@BODY_DESIGN_ASTRA_ROOT@ Registrá sistema, CPU, memoria disponible y procesos pesados antes de empezar. Conservá la planta vacía y el pedido originales.
2. Guardá la carpeta de cada intento sin modificarla. El archivo `sesion-portatil.json` contiene las huellas, el tiempo de preparación, el tiempo de ejecución y el estado de verificación. Un grafo parcial y una respuesta válida son evidencias de progreso. Solo contá una vivienda terminada si se generó su GLB, pasó la auditoría y el intento cumplió el límite.
3. Comprobá el encargo por separado. Revisá los vanos, el plano amueblado, la distancia entre cama y mesa de noche y las sondas por ambiente en `Empezar.html`. Los solapes se comprueban por envolventes simplificadas. La fabricación, los herrajes en movimiento y el desgaste necesitan verificaciones aparte.
4. Si se quiere medir el efecto del lector, compará ambos procedimientos con la misma planta, pedido y condiciones. Identificá cada intervención y registrá también los fallos. Una mejora de software general puede trasladar una regla a otra tarea. La atribución de esa mejora requiere comparar ensayos equivalentes.

## Evidencia de esta edición

El [informe de Mirto y Nardo](file:///@BODY_DESIGN_ASTRA_ROOT@ conserva dos entregas técnicas de Mirto en un mismo equipo físico y una ejecución incompleta de Nardo. Se observaron diferencias de ubicación y de interpretación. No se probó otra computadora física ni se garantiza que una nueva vivienda termine en diez minutos.

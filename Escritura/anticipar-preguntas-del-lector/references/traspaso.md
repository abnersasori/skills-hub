# La información que queda cuando se cierra el chat

## Entrega mínima

- **Meta y destinatario.** ¿Qué podrá decidir el agente y cuál es la prueba de que terminó?
- **Punto de entrada.** ¿Cuál es la versión real, qué contiene el paquete y dónde se consigue lo externo? Preferí rutas relativas al proyecto y símbolos que se puedan buscar. Mantené fuera del documento exportable los datos locales privados.
- **Punto de reanudación.** ¿Cuál fue la última salida contrastada y con qué entrada, versión, estado y presupuesto se obtuvo? Separá trabajo terminado, cambios locales y pruebas propuestas.
- **Decisión.** ¿Por qué se eligió ese camino? ¿Qué alternativa falló y cómo notarlo si vuelve a suceder? Especificá qué depende del caso y qué se conserva al cambiar de entrada.
- **Comprobación.** Entrada → acción reproducible → resultado esperado en sus unidades → señal de fallo → acción segura al fallar. Si se verificó, adjuntá la evidencia. Si requiere una aplicación externa, dejá identificada la dependencia.
- **Salida.** ¿Dónde está el resultado, qué queda pendiente y qué datos protegen la última versión útil?

## Ejemplo de un falso éxito

«Copiá el paisaje» parece suficiente si se tiene el código. Un agente podría encontrar los mapas del suelo y repetirlos, pero cambiar la altura de la cámara, el modelo de iluminación o el detalle de la vegetación. Una captura parecida no aclara cuál de esas variables cambió.

Un traspaso útil identifica la escena y la revisión de referencia, los mapas y sus funciones, el cálculo de altura, la semilla, la hora solar, la exposición, el campo visual, la posición y el estado de carga. En cada proyecto buscá el nombre real de esos campos. Si falta la cámara original, se puede comprobar que los archivos coinciden. La comparación visual exacta sigue pendiente. Indicá qué dato desbloquea ese paso.

Para probarlo, hacé una segunda lectura con otra escena. Mantené la madera y mové la ventana. El lector debe poder decir qué propiedades pertenecen a la madera, cuáles se recalculan y dónde buscar la evidencia de que sólo cambió la luz. No le des las respuestas en la consigna.

## Cuando aparece una pregunta nueva

1. Conservá la pregunta e identificá la acción que iba a tomar el lector.
2. Buscá el dato que lo habría hecho decidir correctamente. Si tiene contexto el autor original, consultale por ese dato cuando corresponda y esté autorizado. En su ausencia buscá las pruebas que dejó.
3. Incorporá la respuesta antes de la decisión. Conservá la fuente y una comprobación. No la relegues a una lista de dudas al final.
4. Entregá el paquete a alguien sin historial. Pedile una acción concreta en un caso que cambie una premisa. Anotá separadamente qué pudo explicar y qué pudo realizar.

# Caso Fresno · Qué se transfirió a Qwen3.5 2B

La pregunta del usuario fue si un agente pequeño podía completar el trabajo con una buena separación de tareas. Codex escribió las solicitudes y programó el soporte. El modelo local no recibió las ubicaciones de una cocina terminada. Recibió dos dibujos, nombres, restricciones y opciones construidas por el sistema.

1. Una llamada para leer 4.500 × 4.910 mm y elegir acabados.
2. Una llamada para seleccionar cuatro productos entre 18 nombres visibles.
3. Cuatro decisiones de ubicación con las alternativas que midió y filtró el programa.
4. Construcción y pruebas de malla y circulación a cargo del software.

La repetición integral en CPU terminó en 428,456 segundos. La primera había guardado el mismo GLB antes de un error del verificador con los nombres de los accesos. Coincidieron las seis respuestas y el archivo 3D. La temperatura era 0,15. No se ajustaron los pesos.

En otro control con veinte posiciones visibles, permitir cualquier respuesta produjo 3 de 12 funciones utilizables. Restringir las respuestas compatibles produjo 12 de 12. Al congelar también el estado de cada decisión, solo 1 de 12 respuestas libres admitió una continuación según el filtro. Las reglas son conservadoras. No toda opción excluida implica colisión física.

La variante posterior calculó el menor trayecto en la rejilla entre refrigerador, fregadero y estufa. Pasó de 7,87 a 3,10 m. Los 1,61 s solo cubren el cálculo y montaje adicional con información ya obtenida. El programa eligió las posiciones de esa variante. La prueba corresponde a cuatro módulos cerrados, sin ensayar puertas ni instalaciones.

## Evidencia local

- [Paper de 21 páginas](../../N%C3%BAcleo%20determinista%20y%20modelo%20peque%C3%B1o.pdf), también accesible desde el lector PDF de Skills.
- [Laboratorio y archivos originales](file:///@BODY_DESIGN_ASTRA_ROOT@
- [Video narrado](file:///~/Videos/chat%20gpt/Furniture%20Design/Fresno%20-%20Cocina%20por%20decisiones.mp4).

Para transferir la técnica, cambiá el catálogo, las restricciones y el verificador. No traslades las medidas de la cocina a otro dominio.

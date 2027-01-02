---
name: dividir-y-verificar-tareas
description: Planificar el amueblamiento de una vivienda por bloques con dependencias, validar propuestas y preparar la entrega 3D. Sirve para un agente que ejecuta Python sobre una planta ortogonal en milímetros.
---

# Un pedido, decisiones por bloques

Conservá la meta, el plazo y el formato del encargo durante toda la sesión. El encargo y los recursos determinan el motor, el catálogo y las operaciones permitidas. Elegí un criterio global de diseño y el orden de los ambientes. Delegá al programa la aritmética repetitiva y usá cada revisión para atender el problema concreto que encontró.

## Ejecutá el grafo

El directorio de trabajo tiene los insumos. Ejecutá `python -B scripts/bloques.py` o importá `Agenda` desde ese archivo. El programa deriva los nodos del plano y del catálogo. Cada bloque contiene un ambiente con sus huecos, cotas y piezas pendientes. Usá esos datos para ubicar primero los grupos que limitan al resto. Conservá relaciones entre ambientes y accesos. Poné las alternativas en orden de preferencia. El programa ensaya solo las que propongas y registra las elegidas.

```python
import sys
sys.path.insert(0, "scripts")
from bloques import Agenda
p = Agenda()  # para retomar desde el disco, Agenda().retomar()
for zona in p.orden:
    print(p.bloque(zona))
# ideas es un diccionario de identificador a oferta. Armalo con tus propias decisiones.
print(p.proponer(ideas))
# Corregí solo las zonas rechazadas con otra llamada a proponer.
cajas = p.cerrar("Criterio espacial que aplicaste")
```

Una oferta puede ser una lista `[pared, porcentaje, retiro_mm]` o una cadena como `"O28+120 E72"` para proponer dos posiciones del mismo objeto. N, E, S y O indican el respaldo. El porcentaje corre de oeste a este o de norte a sur. El retiro se suma al margen de 100 mm. Podés enviar varios ambientes en una llamada. Cada tramo se evalúa por separado. Otra entrada posible es `python -B scripts/bloques.py ideas.json`, con un objeto de claves `ideas` y `motivo`.

## Revisá y entregá

- `estado-bloques.json` conserva el grafo, los candidatos y la revisión de cada ambiente. Al rechazar un bloque, leé el motivo y cambiá solo lo necesario. Si una objeción carece de una infracción demostrable, dejala anotada y seguí con la próxima tarea.
- Al cerrar se generan `decision.json`, `cajas.json` y `control-bloques.json`. Usá las claves `caja` [x,y,ancho,fondo], `centro`, `normal`, `giro` en grados y `alto` en mm para conservar la elección. Los avisos de frente y ventana requieren una mirada. El control preliminar usa rectángulos y faltan las verificaciones del modelo construido.
- Si te corresponde modelar, separá envolvente con huecos, familias de mobiliario, materiales, luz y cámaras en funciones. Usá el frente local +Y. Hacé coherentes la altura de la lente, el encuadre cercano y el sujeto que se nombra en cada plano. Si el entorno ya genera la geometría, verificá los ajustes documentados.
- Reservá el presupuesto indicado en los recursos para producir el video. Antes de empezar comprobá que estén todos los archivos de entrada. Una vez exportado, inspeccioná los resultados que permita el plazo. Separá decisiones del agente, ajustes del programa y verificaciones pendientes.

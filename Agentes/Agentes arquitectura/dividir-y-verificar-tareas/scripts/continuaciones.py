"""Muestra opciones que permiten completar una asignación. Sin red ni consultas a modelos."""
import json
from pathlib import Path
from functools import lru_cache
import sys

def opciones(datos):
    cap = datos["capacidad"]
    tareas = datos["tareas"]
    prefijo = datos.get("elegidas", [])
    if not isinstance(cap, dict) or not cap or any(type(v) is not int or v < 0 for v in cap.values()):
        raise ValueError("Se requieren capacidades enteras no negativas")
    if not isinstance(tareas, list) or not isinstance(prefijo, list) or len(prefijo) > len(tareas):
        raise ValueError("Longitud del prefijo o lista de tareas no válida")
    nombres = list(cap)
    puestos = []
    for tarea in tareas:
        valores = tarea["opciones"]
        if not isinstance(valores, list) or any(x not in cap for x in valores):
            raise ValueError("Revisá los recursos en las opciones de cada tarea")
        puestos.append(tuple(nombres.index(x) for x in dict.fromkeys(valores)))
    def ocupar(estado, j):
        return estado[:j] + (estado[j]-1,) + estado[j+1:]
    @lru_cache(maxsize=None)
    def completan(i, estado):
        if i == len(tareas):
            return True
        return any(estado[j] > 0 and completan(i+1, ocupar(estado, j)) for j in puestos[i])
    estado = tuple(cap.values())
    for i, x in enumerate(prefijo):
        j = nombres.index(x)
        if j not in puestos[i] or estado[j] < 1:
            raise ValueError("Elección incompatible en " + tareas[i]["nombre"])
        estado = ocupar(estado, j)
    i = len(prefijo)
    if i == len(tareas):
        return {"estado":"completo", "elegidas":prefijo}
    permitir = [nombres[j] for j in puestos[i] if estado[j] > 0 and completan(i+1, ocupar(estado, j))]
    return {"tarea": tareas[i]["nombre"], "opciones": permitir,
            "estado": "sin continuación" if not permitir else "forzada" if len(permitir) == 1 else "elegir"}

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python -B continuaciones.py caso.json")
    try:
        caso = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
        print(json.dumps(opciones(caso), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(str(exc))

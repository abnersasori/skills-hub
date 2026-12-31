"""Planificación dinámica por incertidumbre de elección, dependencias y texto."""
import math

def estimar(texto):
    return math.ceil(len(texto.encode("utf-8")) / 2.25) + 12

def agrupar(tareas, contexto, fijos=0, tope_bits=20):
    """Cada entrada tiene clave, entrada, salida, opciones y recursos que pueden cambiar.
    Ningún lote mezcla elecciones que modifican mutuamente sus opciones admisibles.
    """
    limite = int(contexto*.80)
    lote, usados, bits, bloqueos = [], fijos, 0, set()
    for clave, entrada, salida, opciones, conflictos in tareas:
        coste = entrada+salida
        incertidumbre = math.log2(max(1, opciones))
        razon = ('dependencia' if bloqueos.intersection(conflictos) else
                 'contexto' if usados+coste > limite else
                 'alternativas' if bits+incertidumbre > tope_bits else '')
        if lote and razon:
            yield lote, razon, usados, round(bits,2)
            lote, usados, bits, bloqueos = [], fijos, 0, set()
        if fijos+coste>limite:
            raise ValueError('Dividir la unidad que excede el contexto antes de consultar')
        lote.append(clave)
        bloqueos.update(conflictos)
        usados+=coste
        bits+=incertidumbre
    if lote:
        yield lote, 'fin del grupo', usados, round(bits,2)

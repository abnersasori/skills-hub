"""Agenda persistente. El modelo escoge las precedencias locales y el orden entre nodos listos."""
from graphlib import TopologicalSorter
from local2b import enum, obj, guardar, M
from por_turnos import CAT, NOMBRES, barajar

SALAS = tuple(dict.fromkeys(v[-1] for v in CAT.values()))
LOTES = (('frentes', 'tiradores'), ('encimera', 'azulejos'), ('piso', 'sofa'), ('mesa', 'manta'))

def agrupar(orden):
    return {n: [k for k in orden if CAT[k][-1] == n] for n in SALAS}

def planificar(s, motor, orden):
    grupos = agrupar(orden)
    salas = barajar(SALAS, 9803)
    lineas = []
    for n in salas:
        _, _, w, h = motor.p['zonas'][n]
        lineas.append(f"{n} ({w} × {h} mm, {len(motor.huecos[n])} huecos) = " + ', '.join(grupos[n]))
    msg = (f"Pedido: {s.meta}\nPlanificá antes de colocar. Elegí qué mueble fijar primero "
           "en cada ambiente. Los demás de ese ambiente dependerán de esa elección. "
           "Priorizá lo que más condicione la circulación o la ubicación de los otros.\n" +
           '\n'.join(lineas) + "\nElegí también en qué ambiente empezar (inicio).")
    esquema = obj(**{n: enum(grupos[n]) for n in salas}, inicio=enum(salas))
    decision = s.pedir('planificar', msg, esquema, salida=140)
    return Agenda(s, decision, s.n)

class Agenda:
    def __init__(self, s, decision, consulta):
        self.s = s
        self.eleccion = dict(decision)
        self.primero = decision[decision['inicio']]
        self.etapas = {}
        def nodo(codigo, tipo, requiere, autor, **extra):
            self.etapas[codigo] = dict(tipo=tipo, requiere=requiere, dependencias_por=autor,
                                       estado='pendiente', **extra)
        nodo('plano', 'lectura', [], 'programa')
        self.etapas['plano']['estado'] = 'verificado'
        for k, info in CAT.items():
            zona = info[-1]
            raiz = decision[zona]
            if raiz not in CAT or CAT[raiz][-1] != zona:
                raise ValueError('Precedencia fuera de su ambiente')
            nodo(k, 'ubicacion', ['plano'] if k == raiz else [raiz], M, zona=zona)
        nodo('auditoria', 'validacion', list(CAT), 'programa')
        anterior = 'auditoria'
        for i, par in enumerate(LOTES, 1):
            clave = 'materiales-' + str(i)
            nodo(clave, 'acabados', [anterior], 'programa', superficies=list(par))
            anterior = clave
        nodo('exportar', 'malla', [anterior], 'programa')
        nodo('comprobar', 'lectura_glb', ['exportar'], 'programa')
        enlaces = {k: v['requiere'] for k, v in self.etapas.items()}
        if not all(set(l) <= enlaces.keys() for l in enlaces.values()):
            raise ValueError('Dependencias inexistentes')
        testigo = list(TopologicalSorter(enlaces).static_order())
        self.doc = dict(formato='agenda/1', meta=s.meta, consulta_plan=consulta, orden_topologico_posible=testigo,
                        primeras=self.eleccion, nodos=self.etapas, secuencia=[], revisiones=[])
        self.actualizar({}, [])
        s.evento('Qwen planificó los seis ambientes con muebles', inicio=self.primero)

    def listas(self, ids, resueltas, actual=''):
        """Durante una propuesta se pregunta por el sucesor condicional a su aceptación."""
        hechas = set(resueltas) | {'plano'}
        if actual:
            hechas.add(actual)
        return [k for k in ids if k not in hechas and set(self.etapas[k]['requiere']) <= hechas]

    def actualizar(self, estado, historial):
        # Una retirada en auditoría conserva las posiciones ya aceptadas y marca la revisión.
        vigentes = {z['grupo'][0]: z for z in historial if z['aceptado'] and not z.get('retirado')}
        if set(estado) != set(vigentes):
            raise ValueError('El estado y el grafo de tareas se desincronizaron')
        for k in CAT:
            nodo = self.etapas[k]
            if k in vigentes:
                nodo.update(estado='aceptado', codigo=vigentes[k]['codigo'], consulta=vigentes[k]['consulta'])
            else:
                nodo['estado'] = 'pendiente'
                nodo.pop('codigo', None)
                nodo.pop('consulta', None)
        self.doc['secuencia'] = list(vigentes)
        self.doc['revisiones'] = [z['grupo'][0] for z in historial if z.get('retirado')]
        self.doc['listas'] = self.listas(CAT, estado)
        self.grabar()

    def confirmar(self, nombre, **datos):
        nodo = self.etapas[nombre]
        if any(self.etapas[k]['estado'] not in ('aceptado','verificado') for k in nodo['requiere']):
            raise ValueError('Dependencia pendiente antes de ' + nombre)
        nodo.update(estado='verificado', **datos)
        self.grabar()

    def grabar(self):
        guardar(self.s.out / 'grafo-tareas.json', self.doc)

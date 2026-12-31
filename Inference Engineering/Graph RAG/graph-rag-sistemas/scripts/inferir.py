"""Demostración local de resolución por dependencias con evidencia explícita.
Python 3.10+. No conecta a servicios, ejecuta reglas externas ni modifica el grafo.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

RAIZ=Path(__file__).resolve().parents[1]
CASOS=RAIZ/'references/casos.json'

def exigir(ok,detalle):
    if not ok:raise ValueError(detalle)

def cargar(ruta=CASOS):
    with ruta.open('rb')as f:raw=f.read(2097153)
    exigir(len(raw)<=2097152,'Usá un recorte de hasta 2 MiB para la demostración.')
    def pares(items):
        out={}
        for k,v in items:
            exigir(k not in out,'Clave repetida en el archivo.')
            out[k]=v
        return out
    datos=json.loads(raw.decode('utf-8-sig'),object_pairs_hook=pares)
    exigir(datos['formato']==1 and isinstance(datos['sistemas'],dict),'Formato incompatible.')
    return datos['sistemas']

def separar(literal):
    return literal.removeprefix('!'),not literal.startswith('!')

class Sistema:
    """Un id por proposición y una sola versión, entidad e instante por consulta."""
    def __init__(self,d,escenario='base'):
        self.d=d
        self.nodos=d['nodos']
        self.datos=defaultdict(list)
        self.reglas=defaultdict(list)
        self.fuera=defaultdict(list)
        self.escenario=escenario
        self.memoria={}
        self.reutilizados=set()
        def cadena(x):return isinstance(x,str)and x.strip()
        exigir(cadena(d['ambito'])and cadena(d['alcance']),'Falta ámbito o alcance.')
        exigir(0<len(self.nodos)<=256 and len(d['reglas'])<=512,'Seleccioná un subgrafo de hasta 256 proposiciones y 512 reglas.')
        for k,v in self.nodos.items():
            exigir(re.fullmatch('[a-z][a-z0-9_]{0,63}',k)and all(cadena(v[z])for z in ['pregunta','si']),'Proposición incompleta.')
        def fuente(f):
            exigir(f in d['fuentes']and cadena(d['fuentes'][f]),'Falta una fuente.')
        def literal(l):
            k,positivo=separar(l)
            exigir(k in self.nodos and (positivo or cadena(self.nodos[k].get('no'))),'Proposición o negación sin definir.')
            return k,positivo
        exigir(escenario in d['escenarios'],'Escenario desconocido.')
        exigir(d['preguntas']and all(k in self.nodos for k in d['preguntas']),'Falta una meta.')
        for z in d['hechos']+d['escenarios'][escenario]:
            exigir(isinstance(z,list)and len(z)in (2,3),'Dato inválido.')
            k,pos=literal(z[0]);fuente(z[1])
            if len(z)==3 and z[2]!=d['ambito']:
                self.fuera[k].append(dict(fuente=z[1],ambito=z[2]))
            else:self.datos[k].append((pos,z[1]))
        for r in d['reglas']:
            k,pos=literal(r['entonces']);fuente(r['fuente'])
            exigir(isinstance(r['si'],list)and r['si']and len(r['si'])<=32,'Revisá las premisas de la regla.')
            deps=[literal(p)for p in r['si']]
            exigir(len({i for i,v in deps})==len(deps),'La misma condición se repite en una regla.')
            self.reglas[k].append((pos,r['fuente'],deps))

    def consultar(self,metas):
        exigir(metas and all(k in self.nodos for k in metas),'Meta desconocida.')
        self.memoria.clear();self.reutilizados.clear()
        citas=set();orden=[];cortes=[]
        def visitar(k,activos):
            if k in activos:
                ciclo=activos[activos.index(k):]+[k]
                cortes.append(ciclo)
                return dict(estado='ciclo',valor=None,faltan=[k])
            if k in self.memoria:
                self.reutilizados.add(k)
                return self.memoria[k]
            z=self.nodos[k]
            apoyos={True:[],False:[]}
            faltan=[];discrepan=[];refutadas=[]
            for sentido,f in self.datos[k]:
                apoyos[sentido].append(dict(fuente=f,tipo='dato'))
                citas.add(f)
            for sentido,f,deps in self.reglas[k]:
                hijas=[(i,p,visitar(i,activos+[k]))for i,p in deps]
                negadas=[i for i,p,h in hijas if h['valor']is not None and h['valor']!=p]
                if negadas:
                    refutadas.extend(negadas)
                    continue
                if all(h['valor']==p for i,p,h in hijas):
                    apoyos[sentido].append(dict(fuente=f,tipo='regla',
                        requiere=[(''if p else '!')+i for i,p,h in hijas]))
                    citas.add(f)
                else:
                    for i,p,h in hijas:
                        if h['estado']=='conflicto':discrepan.extend(h['faltan'])
                        elif h['valor']is None:faltan.extend(h['faltan'])
            a,b=bool(apoyos[True]),bool(apoyos[False])
            if a and b:
                estado='conflicto';valor=None;faltan=[k]
                respuesta='Hay respaldo para dos resultados incompatibles. Hay que contrastar las fuentes.'
            elif a or b:
                valor=a
                estado='respaldada'if a else 'refutada'
                respuesta=z['si']if a else z['no'];faltan=[]
            else:
                valor=None
                estado='conflicto'if discrepan else 'pendiente'
                faltan=list(dict.fromkeys(discrepan+faltan))or[k]
                respuesta=('Una premisa tiene resultados incompatibles.' if discrepan else
                           'Falta evidencia suficiente para responder.')
            res=dict(id=k,pregunta=z['pregunta'],estado=estado,valor=valor,respuesta=respuesta,
                     a_favor=apoyos[True],en_contra=apoyos[False],faltan=faltan)
            if self.fuera.get(k):res['excluidas_por_ambito']=self.fuera[k]
            if refutadas:res['condiciones_incumplidas']=sorted(set(refutadas))
            orden.append(k);self.memoria[k]=res
            return res
        for meta in metas:visitar(meta,[])
        # El evaluador exige que las premisas se puedan ordenar en cada instante.
        # Un ciclo de navegación es válido fuera de este grafo de dependencias.
        if cortes:
            raise ValueError('Dependencia circular en el mismo instante. Identificá el estado anterior o separá la regla. Ciclo '+str(cortes[0]))
        respuestas=[]
        for k in metas:
            res=self.memoria[k]
            respuestas.append(dict(id=k,pregunta=res['pregunta'],respuesta=res['respuesta'],estado=res['estado'],
                                   comprobar=[self.nodos[j]['pregunta']for j in res['faltan']]))
        return dict(ambito=self.d['ambito'],escenario=self.escenario,alcance=self.d['alcance'],
            respuestas=respuestas,pruebas=[self.memoria[k]for k in orden],reutilizados=sorted(self.reutilizados),
            fuentes={f:self.d['fuentes'][f]for f in sorted(citas)})

def vista(sistema,caso,mapa):
    """Un contrato para planificar una visualización. No envía comandos al visor."""
    exigir(mapa['version']==1 and caso in mapa['casos'],'Este sistema carece de un contrato de vista.')
    v=mapa['casos'][caso]
    exigir(v['ambito']==sistema.d['ambito'],'No se puede combinar la ubicación con datos de otro contexto.')
    exigir(len({r['id']for r in v['puertos']})==len(v['puertos'])>0,'Identificá cada conexión.')
    exigir(all(all(isinstance(r[c],str) and r[c].strip() for c in ('desde','canal','hasta','variable','unidad'))for r in v['puertos']),'Falta una entrada, salida o magnitud.')
    solicitar=list(dict.fromkeys([v['pieza'],v['dato']]+[x['id']for x in v['planos']]))
    informe=sistema.consultar(solicitar)
    datos={h['id']:h for h in informe['respuestas']}
    fuente={h['id']:[p['fuente']for p in h['a_favor']+h['en_contra']]for h in informe['pruebas']}
    sensor=datos[v['dato']]
    estado=sensor['estado']
    if estado=='pendiente':criterio=v['si_falta']
    elif estado=='conflicto':criterio='Mostrar en paralelo los datos incompatibles y su procedencia. Suspender el efecto dependiente.'
    else:criterio=sensor['respuesta']
    return dict(contrato='vista-de-sistema/1',ambito=v['ambito'],caso=caso,escenario=sistema.escenario,
        alcance=sistema.d['alcance'],modo=v['modo'],identidad=v['identidad'],inicio=v['ancla'],pregunta=v['pregunta'],
        puertos=v['puertos'],pieza=datos[v['pieza']],senal=sensor,representacion=criterio,
        vistas=[dict(**p,resultado=datos[p['id']],referencias=fuente[p['id']])for p in v['planos']],
        comparar=v['comparar'],volver_a=v['ancla'],evidencia=informe['pruebas'],fuentes=informe['fuentes'])

def ejecutar(argv=None):
    p=argparse.ArgumentParser(description='Preguntas encadenadas sobre un sistema, con prueba y faltantes.')
    p.add_argument('--archivo',type=Path,default=CASOS)
    p.add_argument('--caso',default='circuito')
    p.add_argument('--escenario',default='base')
    p.add_argument('--meta',nargs='+')
    p.add_argument('--listar',action='store_true')
    p.add_argument('--breve',action='store_true')
    p.add_argument('--vista',action='store_true',help='Preparar un contrato para la skill de realidad aumentada.')
    p.add_argument('--mapa',type=Path,help='Archivo de vistas para un sistema propio.')
    args=p.parse_args(argv)
    datos=cargar(args.archivo)
    if args.listar:
        return {k:dict(preguntas=v['preguntas'],escenarios=list(v['escenarios']),metas=list(v['nodos']))for k,v in datos.items()}
    exigir(args.caso in datos,'No existe ese caso. Usá --listar.')
    d=datos[args.caso]
    if args.vista:
        exigir(not args.meta and not args.breve,'La vista necesita la cadena completa de evidencia.')
        exigir(args.archivo==CASOS or args.mapa,'Al cambiar de grafo, indicá --mapa con sus propias vistas.')
        p=args.mapa or (RAIZ/'references/vistas.json')
        exigir(p.is_file()and p.stat().st_size<=2097152,'Mapa de vistas no disponible.')
        return vista(Sistema(d,args.escenario),args.caso,json.loads(p.read_text('utf-8-sig')))
    informe=Sistema(d,args.escenario).consultar(args.meta or d['preguntas'])
    if args.breve:informe.pop('pruebas')
    return informe

if __name__=='__main__':
    try:print(json.dumps(ejecutar(),indent=2,ensure_ascii=False))
    except (KeyError,TypeError,ValueError,RecursionError,OSError,AttributeError)as e:
        print('No se pudo resolver la consulta.',str(e),file=sys.stderr)
        sys.exit(2)


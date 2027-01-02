"""Ensayo local de grafos acíclicos. Python 3.10 o superior, sólo biblioteca estándar."""
from __future__ import annotations
from pathlib import Path
from contextlib import nullcontext
from statistics import mean, median
from copy import deepcopy
from collections import Counter
import argparse, hashlib, json, math, re, time

def canon(valor):
    return json.dumps(valor,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()

def firma(valor):
    return hashlib.sha256(canon(valor)).hexdigest()

def guardar(ruta,obj):
    blob=canon(obj)
    with Path(ruta).open('xb') as f:
        f.write(blob+b'\n')

def leer(ruta):
    def unicos(pares):
        r={}
        for k,v in pares:
            if k in r:raise ValueError('Clave JSON repetida '+k)
            r[k]=v
        return r
    val=json.loads(Path(ruta).read_bytes(),object_pairs_hook=unicos)
    canon(val)
    return val

def exigir(ok,causa):
    if not ok:raise ValueError(causa)

def nombre(k):
    return isinstance(k,str) and re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9._-]{0,63}',k)

def orden(g,permitidos=None):
    """Valida todo el DAG antes de hacer solicitudes. Todos los nodos contribuyen a la salida."""
    canon(g)
    exigir(isinstance(g,dict) and set(g)=={'id','nodos','salida'} and nombre(g['id']),'Se requieren id, nodos y salida')
    red=g['nodos']
    exigir(isinstance(red,dict) and red and all(nombre(i) for i in red),'Identificador de nodo incorrecto')
    exigir(nombre(g['salida']) and g['salida'] in red,'Falta la salida')
    for k,n in red.items():
        exigir(isinstance(n,dict) and set(n)=={'op','dep','p'} and nombre(n['op']) and isinstance(n['p'],dict),'Contrato de nodo incorrecto en '+k)
        d=n['dep']
        exigir(isinstance(d,list) and all(nombre(v) and v in red for v in d) and len(set(d))==len(d),'Dependencia ausente o repetida en '+k)
        if permitidos is not None:exigir(n['op'] in permitidos,'Operación desconocida en '+k)
    pendientes=set(red);hechos=[]
    while pendientes:
        capa=sorted(k for k in pendientes if pendientes.isdisjoint(red[k]['dep']))
        exigir(capa,'Ciclo en '+','.join(sorted(pendientes)))
        pendientes.difference_update(capa);hechos.extend(capa)
    usados={g['salida']}
    for k in reversed(hechos):
        if k in usados:usados.update(red[k]['dep'])
    exigir(usados==set(red),'Hay operaciones sin efecto en la salida')
    return hechos

def diferencias(a,b):
    orden(a);orden(b)
    x,y=a['nodos'],b['nodos']
    return dict(agregados=sorted(y.keys()-x.keys()),retirados=sorted(x.keys()-y.keys()),
                cambios={k:{q:[x[k][q],y[k][q]] for q in x[k] if x[k][q]!=y[k][q]}
                      for k in sorted(x.keys()&y.keys()) if x[k]!=y[k]},salida=[a['salida'],b['salida']])

def ejemplo_nodo(op,dep=(),**p):return dict(op=op,dep=list(dep),p=p)

class Contexto:
    """El adaptador aplica el plazo a su servicio. Se registran también los intentos fallidos."""
    def __init__(self,motor,limites):
        self.abrir=motor
        self.lim=deepcopy(limites)
        self.inicio=time.perf_counter()
        self.pasos=[]
        self.nodo=''
    def reloj(self):return time.perf_counter()-self.inicio
    def restante(self):return self.lim['segundos']-self.reloj()
    def comprobar(self):
        if self.restante()<=0:raise TimeoutError('plazo')
    def consulta(self,pedido):
        self.comprobar()
        if len(self.pasos)>=self.lim['llamadas']:raise TimeoutError('llamadas')
        tr=dict(nodo=self.nodo,pedido=firma(pedido),entrada=None,salida=None)
        self.pasos.append(tr)
        t=self.reloj()
        try:
            r=self.abrir(deepcopy(pedido),self.restante())
            exigir(isinstance(r,dict) and 'respuesta' in r,'Contrato de respuesta')
            for k in ('entrada','salida'):
                v=r.get(k)
                exigir(v is None or type(v) is int and v>=0,'Consumo inválido')
                tr[k]=v
            tr['respuesta']=firma(r['respuesta'])
            if 'tope_tokens' in self.lim:
                if any(i[q] is None for i in self.pasos for q in ('entrada','salida')):
                    raise ValueError('Falta consumo de tokens con tope activo')
                if sum(i['entrada']+i['salida'] for i in self.pasos)>self.lim['tope_tokens']:
                    raise TimeoutError('tokens')
            self.comprobar()
            return r['respuesta']
        finally:tr['segundos']=round(self.reloj()-t,6)

def correr(g,caso,funciones,verificar,motor,limites):
    sec=orden(g,funciones);v={};log=[];x=Contexto(motor,limites);r=dict(grafo=g['id'],caso=caso['id'],nodos=log,
                 consultas=x.pasos,correcto=False,puntos=0,medida=None,fallo=None)
    try:
        for k in sec:
            n=g['nodos'][k];x.nodo=k;x.comprobar()
            entradas=[deepcopy(v[q]) for q in n['dep']] if n['dep'] else [deepcopy(caso['entrada'])]
            paso=dict(id=k,entrada=firma(entradas),salida=None)
            log.append(paso);t=x.reloj()
            try:
                v[k]=funciones[n['op']](entradas,deepcopy(n['p']),x)
                paso['salida']=firma(v[k])
            finally:paso['segundos']=round(x.reloj()-t,6)
            x.comprobar()
        x.nodo='verificador'
        salida=deepcopy(v[g['salida']])
        res=verificar(salida,deepcopy(caso))
        exigir(type(res) is dict and type(res.get('ok')) is bool and type(res.get('puntos')) in (int,float)
               and 0<=res['puntos']<=100,'Medida inválida')
        canon(res);x.comprobar()
        r.update(correcto=res['ok'],puntos=res['puntos'],medida=res)
    except Exception as e:
        r['fallo']=dict(nodo=x.nodo,tipo=type(e).__name__)
        if isinstance(e,TimeoutError) and str(e) in ('plazo','llamadas','tokens'):r['fallo']['limite']=str(e)
    r['segundos']=round(x.reloj(),6)
    return r

def resumen(filas):
    exigir(filas,'Sin ejecuciones')
    tot=lambda k:sum(i[k] for r in filas for i in r['consultas']) if all(i[k]!=None for r in filas for i in r['consultas']) else None
    return dict(n=len(filas),aceptados=sum(t['correcto'] for t in filas),errores=sum(bool(t['fallo']) for t in filas),
                media=mean(t['puntos'] for t in filas),mediana_s=median(t['segundos'] for t in filas),
                total_s=sum(t['segundos'] for t in filas),llamadas=sum(len(t['consultas']) for t in filas),
                entrada=tot('entrada'),salida=tot('salida'))

def supera(x,y,umbral):
    """La política por defecto exige ganancia de puntos, sin perder entregas ni sumar errores."""
    return x['aceptados']>=y['aceptados'] and x['errores']<=y['errores'] and x['media']>y['media'] and x['media']-y['media']>=umbral

def registrar(raiz,objetivo,base,desarrollo,reserva,modelos,limites,umbral,version,politica):
    raiz=Path(raiz)
    exigir(isinstance(objetivo,str)and objetivo.strip()and version and politica,'Documentar meta, versión y criterio')
    orden(base)
    exigir(len(modelos)>0 and all(isinstance(x,str) and x.strip() for x in modelos) and len(set(modelos))==len(modelos),'Modelos inválidos')
    exigir(type(umbral) in (int,float)and 0<=umbral<=100,'Umbral inválido')
    exigir(type(limites.get('segundos')) in (int,float)and limites['segundos']>0 and type(limites.get('llamadas')) is int and limites['llamadas']>=0,'Límites inválidos')
    exigir(set(limites)<={'llamadas','segundos','tope_tokens'},'Límite no soportado')
    if 'tope_tokens'in limites:exigir(type(limites['tope_tokens'])is int and limites['tope_tokens']>0,'Tope inválido')
    exigir(desarrollo and reserva,'Separar desarrollo y reserva')
    vistos=set();entradas=set();lotes={}
    for f,cs in [('desarrollo',desarrollo),('reserva',reserva)]:
        lotes[f]=[]
        for c in cs:
            i=c['id'];h=firma(c['entrada'])
            exigir(nombre(i) and i not in vistos and h not in entradas,'Identificador o entrada repetida')
            vistos.add(i);entradas.add(h);lotes[f].append([i,firma(c)])
    plan=dict(version=version,objetivo=objetivo,base=firma(base),lotes=lotes,modelos=list(modelos),limites=limites,
              umbral=umbral,criterio=politica,regla='Ganancia mínima positiva en puntos, sin menos aceptados ni más errores.')
    canon(plan);raiz.mkdir(parents=True,exist_ok=True)
    guardar(raiz/'protocolo.json',plan);guardar(raiz/'original.json',base)
    return firma(plan)

def comprobar_plan(raiz,h):
    plan=leer(Path(raiz)/'protocolo.json');g=leer(Path(raiz)/'original.json')
    exigir(h==firma(plan) and firma(g)==plan['base'],'Cambió el protocolo o el original')
    return plan,g

def registrar_variante(raiz,h,g,motivo):
    raiz=Path(raiz)
    plan,b=comprobar_plan(raiz,h)
    orden(g)
    exigir(isinstance(motivo,str)and motivo.strip(),'Falta la hipótesis')
    exigir(g['id']!=b['id'] and (g['nodos'],g['salida'])!=(b['nodos'],b['salida']),'Variante idéntica o id reutilizado')
    exigir(not (raiz/'seleccion.json').exists()and not (raiz/'candidatos.json').exists(),'El ensayo ya se cerró')
    z=dict(grafo=g,origen=plan['base'],motivo=motivo,diferencia=diferencias(b,g))
    guardar(raiz/('candidato-'+g['id']+'.json'),z)
    return firma(z)

def comparar(plan,grafos,casos,fase,funciones,verificar,servicio,anotar=None):
    exigir([[c['id'],firma(c)] for c in casos]==plan['lotes'][fase],'Los casos o su orden cambiaron')
    ids=[g['id'] for g in grafos]
    exigir(len(ids)==len(set(ids)) and grafos,'Grafos repetidos')
    for g in grafos:orden(g,funciones)
    reporte={}
    for m,modelo in enumerate(plan['modelos']):
        filas={k:[] for k in ids}
        with servicio(modelo) as motor:
            for j,c in enumerate(casos):
                ini=(j+m)%len(grafos)
                for g in grafos[ini:]+grafos[:ini]:
                    r=correr(g,c,funciones,verificar,motor,plan['limites'])
                    filas[g['id']].append(r)
                    if anotar:anotar(modelo,deepcopy(r))
        reporte[modelo]={k:dict(filas=v,resumen=resumen(v))for k,v in filas.items()}
    return reporte

def desarrollar(raiz,h,casos,funciones,verificar,servicio,anotar=None):
    """Mide el original y proporciona únicamente la retroalimentación de desarrollo."""
    raiz=Path(raiz);plan,b=comprobar_plan(raiz,h)
    guardar(raiz/'inicio.json',dict(protocolo=h))
    r=comparar(plan,[b],casos,'desarrollo',funciones,verificar,servicio,anotar)
    guardar(raiz/'diagnostico.json',r)
    return r

def seleccionar(plan,base,dev):
    ganadores={}
    for m in plan['modelos']:
        filas=dev[m];antes=filas[base]['resumen']
        aptos=[k for k,v in filas.items()if supera(v['resumen'],antes,plan['umbral'])]
        def clave(k):
            v=filas[k]['resumen']
            return (-v['aceptados'],-v['media'],v['llamadas'],k)
        ganadores[m]=min(aptos,key=clave)if aptos else base
    return ganadores

def congelar(raiz,h,casos,funciones,verificar,servicio,anotar=None):
    """Repite el control al lado de las variantes, con orden rotativo. Congela un ganador por modelo."""
    raiz=Path(raiz);plan,b=comprobar_plan(raiz,h)
    pro=[leer(x) for x in sorted(raiz.glob('candidato-*.json'))]
    exigir(all(v['origen']==plan['base'] and diferencias(b,v['grafo'])==v['diferencia'] for v in pro),'Hay una variante inválida')
    exigir(leer(raiz/'inicio.json')['protocolo']==h,'Cambió el registro')
    diagnostico=leer(raiz/'diagnostico.json')
    grafos=[b]+[p['grafo']for p in pro]
    exigir([[c['id'],firma(c)] for c in casos]==plan['lotes']['desarrollo'],'Desarrollo distinto')
    for x in grafos:orden(x,funciones)
    guardar(raiz/'candidatos.json',[firma(p)for p in pro])
    dev=comparar(plan,grafos,casos,'desarrollo',funciones,verificar,servicio,anotar)
    sel=seleccionar(plan,b['id'],dev)
    guardar(raiz/'desarrollo.json',dev)
    # Probar en los demás modelos los ganadores ajenos conserva el contraste de transferencia.
    fichas={g['id']:firma(g) for g in grafos}
    cierre=dict(modelos=sel,protocolo=h,grafos=fichas,diagnostico=firma(diagnostico),desarrollo=firma(dev),
                candidatos=firma(pro),prueba=[b['id']]+sorted(set(sel.values())-{b['id']}))
    guardar(raiz/'seleccion.json',cierre)
    return firma(cierre)

def congelados(raiz,h,cierre):
    plan,b=comprobar_plan(raiz,h);sel=leer(raiz/'seleccion.json')
    exigir(firma(sel)==cierre and sel['protocolo']==h,'Cambió la selección')
    pro=[leer(p) for p in sorted(raiz.glob('candidato-*.json'))]
    exigir(firma(pro)==sel['candidatos']and [firma(p)for p in pro]==leer(raiz/'candidatos.json'),'Cambiaron las variantes')
    exigir(firma(leer(raiz/'diagnostico.json'))==sel['diagnostico'],'Cambió el diagnóstico')
    dev=leer(raiz/'desarrollo.json')
    exigir(firma(dev)==sel['desarrollo'] and seleccionar(plan,b['id'],dev)==sel['modelos'],'Cambió el desarrollo')
    grafos={g['id']:g for g in [b]+[p['grafo']for p in pro]}
    exigir({k:firma(g) for k,g in grafos.items()}==sel['grafos'],'Cambió un grafo')
    return plan,b,sel,[grafos[k] for k in sel['prueba']]

def decisiones(plan,b,sel,evaluacion):
    resultado={}
    for m,g in sel['modelos'].items():
        z=evaluacion[m];u=z[b['id']]['resumen'];v=z[g]['resumen']
        ok=supera(v,u,plan['umbral'])
        resultado[m]=dict(recomendado=g if ok else b['id'],probado=g,ganancia=v['media']-u['media'],
              estado='mejora observada' if ok else 'sin candidato' if g==b['id'] else 'sin mejora suficiente')
    return resultado

def confirmar(raiz,h,cierre,casos,funciones,verificar,servicio,anotar=None):
    raiz=Path(raiz);plan,b,sel,gs=congelados(raiz,h,cierre)
    exigir([[c['id'],firma(c)]for c in casos]==plan['lotes']['reserva'],'Reserva distinta')
    for x in gs:orden(x,funciones)
    guardar(raiz/'apertura.json',dict(protocolo=h,seleccion=cierre))
    z=comparar(plan,gs,casos,'reserva',funciones,verificar,servicio,anotar)
    guardar(raiz/'reserva.json',z)
    final=dict(protocolo=h,seleccion=cierre,reserva=firma(z),resultado=decisiones(plan,b,sel,z))
    guardar(raiz/'decision.json',final)
    return final

def revisar(raiz):
    raiz=Path(raiz);f=leer(raiz/'decision.json');plan,b,sel,gs=congelados(raiz,f['protocolo'],f['seleccion'])
    exigir(leer(raiz/'apertura.json')==dict(protocolo=f['protocolo'],seleccion=f['seleccion']),'Apertura ajena')
    for nombre_archivo,fase,ids in [('diagnostico','desarrollo',[b['id']]),('desarrollo','desarrollo',list(sel['grafos'])),('reserva','reserva',sel['prueba'])]:
        z=leer(raiz/(nombre_archivo+'.json'))
        exigir(set(z)==set(plan['modelos']),'Falta un modelo')
        for m in z:
            exigir(set(z[m])==set(ids),'Falta un grafo')
            for k,v in z[m].items():
                filas=v['filas']
                exigir([r['caso']for r in filas]==[c[0] for c in plan['lotes'][fase]],'Casos incompletos')
                exigir(all(r['grafo']==k for r in filas)and v['resumen']==resumen(filas),'Resumen incorrecto')
    exigir(firma(z)==f['reserva']and decisiones(plan,b,sel,z)==f['resultado'],'Decisión inconsistente')
    return f

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('accion',choices=['validar','verificar','comparar'])
    p.add_argument('ruta',type=Path);p.add_argument('otra',type=Path,nargs='?')
    args=p.parse_args()
    if args.accion=='validar':
        g=leer(args.ruta);r=dict(orden=orden(g),huella=firma(g))
    elif args.accion=='verificar':r=revisar(args.ruta)
    else:
        if args.otra is None:p.error('Indicá los dos archivos JSON')
        r=diferencias(leer(args.ruta),leer(args.otra))
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

"""Consulta local, sin red ni escrituras. Python 3.10+. El modelo E5 solo hace falta para texto nuevo."""
from pathlib import Path
from collections import defaultdict, Counter
from array import array
import argparse,base64,hashlib,json,math,os,sys,zlib

RAIZ=Path(__file__).resolve().parent.parent

def leer(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def exigir(cond,motivo):
    if not cond:raise ValueError(motivo)

def comprobar_archivo(ruta,sello):
    estado=hashlib.sha256()
    with ruta.open('rb')as f:
        for bloque in iter(lambda:f.read(524288),b''):estado.update(bloque)
    exigir(estado.hexdigest()==sello,'Huella distinta en '+ruta.name)

def cargar():
    huella=leer(RAIZ/'assets/huellas.json')
    archivos=('references/criterios.json','references/grafo.json','references/pasajes.json','assets/e5.json')
    exigir(huella['version']==1 and set(huella['archivos'])==set(archivos),'Paquete incompatible')
    for item in archivos:comprobar_archivo(RAIZ/item,huella['archivos'][item])
    autor,g,clases,vec=[leer(RAIZ/k)for k in archivos]
    exigir(vec['tipo']=='int8' and vec['d']==384 and vec['filas']==3492,'Codificación incompatible')
    d=zlib.decompressobj()
    raw=d.decompress(base64.b64decode(vec.pop('datos'),validate=True),3492*384+1)
    exigir(len(raw)==3492*384 and d.eof and not d.unused_data and hashlib.sha256(raw).hexdigest()==vec['sha256'],'Datos vectoriales incompletos')
    asociaciones=[('criterio',fila[1],None,fila[2])for fila in autor['pasajes']]
    asociaciones.extend(('operacion',p[1],p[2],p[3])for p in clases)
    exigir(len(asociaciones)==3492,'Faltan asociaciones')
    return autor,g,clases,vec['modelo'],raw,asociaciones

# Referencias de edición ligadas a la identidad de las escenas. No influyen en el coseno.
# Cada par contiene criterio principal y comprobación de lectura.
CORRESPONDENCIA={
 'cuerpo':(347,233),'territorio':(348,235),'preparacion':(346,348),'via':(347,285),
 'sonda':(339,285),'ventana':(339,274),'plano':(274,273),'latido':(276,277),'segmento':(279,259),
 'linea':(347,286),'incision':(286,349),'esternon':(286,233),'separador':(349,287),
 'mamaria':(300,299),'pericardio':(233,347),'conducto':(300,302),'heparina':(348,350),
 'estabilizador':(349,236),'encuentro':(303,298),'union':(304,303),'dos_vias':(302,241),
 'sensor':(248,358),'lectura':(249,350),'control':(354,236),'balance':(351,239),
 'cierre':(349,354),'vigilancia':(354,350),'recuperacion':(346,354),'registro':(268,350),
 'origen':(248,249),'competencia':(241,237),'resistencia':(237,266),'mediciones':(269,250),
 'externa':(250,251),'inversion':(249,265),'relectura':(259,258),'espasmo':(258,260),
 'capa_media':(275,361),'moleculas':(261,343),'distension':(266,235),'nitrato':(260,261),
 'reevaluacion':(260,354),'aporte':(241,239),'pulmon':(235,239),'rinon':(243,239),
 'abdomen':(244,245),'vinculo':(242,266),'laboratorio':(241,365),
 'ecoguia':(277,274),'quirofano':(290,358),'trayecto':(300,302)}
# Marcas públicas desde 1, incluidas ambas puntas. Enlaces de autor, nunca atribuidos al artículo médico.
DETALLE={
 'trayecto':[(1,1,302,298),(2,4,303,347),(5,6,298,300),(7,8,300,298),(9,11,299,301),
             (12,15,300,299),(16,17,303,300),(18,19,304,303),(20,22,241,304),(23,23,302,301)],
 'quirofano':[(1,8,347,348),(9,10,275,347),(11,16,343,261),(17,20,265,239),(21,25,283,284),(26,31,286,287),
              (32,40,290,285),(41,44,284,286),(45,48,349,287),(49,51,244,287),(52,54,290,245),(55,60,245,288),
              (61,66,245,353),(67,72,235,239),(73,79,289,273),(80,81,354,351)]}

def notas(k,j):
    if j is not None and k in DETALLE:
        return next((p,q)for inicio,fin,p,q in DETALLE[k]if inicio<=j+1<=fin)
    return CORRESPONDENCIA[k]

def vincular(datos,r,k,j):
    filas={t[0]:t for t in datos[0]['citas']}
    r['criterios_de_edicion']=[dict(id=i,criterio=filas[i][-1],origen=filas[i][1],linea=filas[i][3]) for i in notas(k,j)]
    return r

def escenas_de(i):
    salida=[]
    for k,pistas in CORRESPONDENCIA.items():
        bloques=[(p,q)for p,q,u,v in DETALLE.get(k,[]) if i in (u,v)]
        if i in pistas or bloques:
            z=dict(comando=ancla(k,None))
            if bloques:
                z['tramos']=[dict(abrir=ancla(k,x-1),hasta=y)for x,y in bloques]
            salida.append(z)
    return salida

def verificar(datos):
    a,g,fragmentos,modelo,b,filas=datos
    ids=set(g['escenas'])
    nodos={q[0]for q in g['entidades']}
    citas={x[0]for x in a['citas']}
    frases={(q[0],q[1])for q in g['frases']}
    clases={(q[0],q[1])for q in g['clases']}
    exigir(len(nodos)==1302 and len(g['aristas'])==3251 and len(citas)==372 and len(a['pasajes'])==469,'Inventarios parciales')
    exigir(len(ids)==51 and len(frases)==561 and len(clases)==131 and clases<=frases,'Faltan lecciones')
    exigir(all('bypass '+k in nodos for k in ids),'Faltan destinos')
    exigir(set(CORRESPONDENCIA)==ids and all(c in citas for w in CORRESPONDENCIA.values()for c in w),'Falta un vínculo de edición')
    for k,tramos in DETALLE.items():
        serie=[j-1 for p,q,_,_ in tramos for j in range(p,q+1)]
        exigir(serie==sorted(j for clave,j in frases if clave==k),'Hay huecos o cruces en '+k)
        exigir(all(c in citas for _,_,x,y in tramos for c in (x,y)),'Hay un criterio sin origen')
    exigir(all(0<=u<len(nodos) and 0<=v<len(nodos) and t for u,v,t,_,_ in g['aristas']),'Relación incompleta')
    exigir(all(q[3]in citas for q in a['miembros']),'Miembro sin procedencia')
    exigir(all((k,i)in clases and (j,p)in frases for k,i,j,p in g['destinos']),'Destino fuera del recorrido')
    exigir(all(f[0]==i+1 for i,f in enumerate(fragmentos)),'Orden de pasajes diferente')
    for r,(amb,k,j,_)in enumerate(filas):
        exigir(k in citas if amb=='criterio'else k in ids and (j is None or (k,j)in frases),'Vector sin fuente')
        exigir(any(b[r*384:r*384+384]),'Vector nulo')
    return dict(modelo=modelo['modelo'],vectores=len(filas),dimensiones=384,escenas=len(ids),frases=len(frases),entidades=len(nodos),relaciones=len(g['aristas']),destinos_docentes=len(g['destinos']),citas=len(citas),temas=len(a['casos']),escenas_con_criterios=len(CORRESPONDENCIA),frases_con_criterios_propios=sum(len([x for x in frases if x[0]==k])for k in DETALLE))

def codificar(texto,raiz,modelo):
    exigir(texto.strip(),'Escribí una pregunta')
    p=raiz.expanduser().resolve()
    for name in ('tokenizer.json','pesos.onnx'):
        if not (p/name).is_file():raise ValueError('Falta el codificador E5 compatible. Indicá --modelo o usá --nodo, --criterio o --parecidos.')
        comprobar_archivo(p/name,modelo[name])
    for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[k]='1'
    try:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
    except ImportError as ex:
        raise ValueError('Para una pregunta nueva usá el Python de Coordinacion/motor con numpy, tokenizers y onnxruntime.')from ex
    ort.disable_telemetry_events()
    tok=Tokenizer.from_file(str(p/'tokenizer.json'))
    tok.enable_truncation(max_length=144)
    f=tok.encode('query: '+texto.strip())
    exigir(not f.overflowing,'Dividí la consulta en preguntas más breves.')
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=opt.inter_op_num_threads=1
    opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    opt.enable_mem_pattern=opt.enable_cpu_mem_arena=False
    for k in ('intra_op','inter_op'):opt.add_session_config_entry('session.'+k+'.allow_spinning','0')
    opt.add_session_config_entry('session.disable_prepacking','1')
    s=ort.InferenceSession(str(p/'pesos.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
    campos={'input_ids':f.ids,'attention_mask':f.attention_mask,'token_type_ids':f.type_ids}
    arg={q.name:np.array([campos[q.name]],dtype=np.int64)for q in s.get_inputs()}
    salida=s.run(['last_hidden_state'],arg)[0]
    mask=arg['attention_mask'][...,None].astype('float32')
    v=((salida*mask).sum(axis=1)/np.maximum(mask.sum(axis=1),1.))[0]
    exigir(v.shape==(384,) and np.isfinite(v).all() and np.linalg.norm(v)>1e-8,'Vector de consulta inválido')
    return np.rint(v/np.linalg.norm(v)*127.).clip(-127,127).astype(np.int8).tobytes()

def ancla(k,j):
    # Solo las ampliaciones tienen ordinal público. Ficha 0 del grafo = escena 1 en la interfaz.
    return 'bypass '+k+(' '+str(j+1) if j is not None and k in ('quirofano','trayecto','ecoguia') else '')

def criterio(a,i):
    def cita(x):
        _,ruta,seccion,linea,texto=next(f for f in a['citas']if f[0]==x)
        return dict(id=x,criterio=texto,origen=ruta,linea=linea,seccion=seccion)
    exigir(any(f[0]==i for f in a['citas']),'Cita desconocida')
    t=cita(i)
    temas=[x[0]for x in a['miembros'] if x[3]==i]
    t['temas']=temas
    t['escenas_de_edicion']=escenas_de(i)
    t['relacionados']=[dict(rol=r,**cita(c))for k,_,r,c in a['miembros']if k in temas and c!=i][:5]
    return t

def nodo(g,k,j,breve=False):
    exigir(k in g['escenas'],'Escena no registrada. Usá --listar.')
    n=g['escenas'][k]
    frases={x[1]:x[2]for x in g['frases']if x[0]==k}
    exigir(j is None or j in frases,'Frase fuera de rango. Elegí entre 1 y '+str(len(frases))+'.')
    r=dict(comando=ancla(k,j),titulo=n['titulo'],pregunta=n['pregunta'])
    if j is not None:
        r.update(numero=j+1,voz=frases[j])
        ficha=next((q[2]for q in g['clases']if q[:2]==[k,j]),None)
        if ficha:r['ficha']=ficha
        r['conexiones']=[dict(abrir=ancla(t,z),frase=z+1,titulo=g['escenas'][t]['titulo'])for u,x,t,z in g['destinos'] if u==k and x==j]
    if not breve:
        for clave in ('entrada','instrumento','resultado','anclas','vinculo'):r[clave]=n[clave]
        r['limite']=n['limite'] if k!='mamaria'else 'La lección T incluye ramas laterales ilustrativas. La ficha histórica de la operación describía la vista previa simplificada.'
        r['vecinos']=[dict(vinculo=t,nodo=g['entidades'][v][0],nombre=g['entidades'][v][2])for u,v,t,_,_ in g['aristas'] if g['entidades'][u][0]=='bypass '+k and t in ('rama','ancla','fundamento','siguiente','anterior')][:12]
        if j is None:r['frases']=[(i+1,x)for i,x in frases.items()]
    if not r.get('ficha',{}).get('fuentes'):r['fuentes']=n['referencias'][:2 if breve else None]
    return r

def vector(b,i):return b[384*i:384*(i+1)]

def buscar(datos,consulta,ambito,n,solo,excluir=None):
    a,g,_,_,b,filas=datos
    orig=array('b',consulta)
    norma=math.sqrt(sum(x*x for x in orig))
    exigir(norma>0 and len(orig)==384,'Pregunta sin representación')
    mejores={}
    for i,(amb,k,j,campo)in enumerate(filas):
        if ambito!='todo'and ambito!=amb or solo and k!=solo or (amb,k,j)==excluir:continue
        v=array('b',vector(b,i))
        score=sum(p*q for p,q in zip(orig,v))/(norma*math.sqrt(sum(q*q for q in v)))
        clave=(amb,k,j)
        if clave not in mejores or mejores[clave][0]<score:mejores[clave]=(score,campo)
    salida=[]
    for (amb,k,j),(score,campo) in sorted(mejores.items(),key=lambda par:-par[1][0])[:n]:
        registro=vincular(datos,nodo(g,k,j,True),k,j)if amb=='operacion'else criterio(a,k)
        salida.append(dict(ambito=amb,coseno=round(score,5),campo=campo,**registro))
    return salida

def main():
    q=argparse.ArgumentParser(description='Contexto portátil de Anatomy Astra. Consulta de solo lectura.')
    grupo=q.add_mutually_exclusive_group(required=True)
    grupo.add_argument('--verificar',action='store_true')
    grupo.add_argument('--listar',action='store_true')
    grupo.add_argument('--nodo')
    grupo.add_argument('--criterio',type=int)
    grupo.add_argument('--pregunta')
    grupo.add_argument('--parecidos',metavar='NODO')
    q.add_argument('--frase',type=int,help='Posición para el lector, desde 1.')
    q.add_argument('--ambito',choices=['operacion','criterio','todo'],default='operacion')
    q.add_argument('--dentro',help='Acotar una búsqueda a la escena seleccionada, por ejemplo trayecto.')
    q.add_argument('--limite',type=int,choices=range(1,11),default=3)
    q.add_argument('--modelo',type=Path,default=Path.home()/'Documents/Anatomy Astra/Coordinacion/busqueda')
    args=q.parse_args()
    datos=cargar()
    a,g,_,mod,b,filas=datos
    j=None if args.frase is None else args.frase-1
    if j is not None:exigir(args.nodo or args.parecidos,'--frase se usa con --nodo o --parecidos')
    if args.dentro:exigir(args.dentro in g['escenas'] and args.ambito!='criterio','Ámbito desconocido')
    if args.verificar:return verificar(datos)
    if args.listar:return [(k,z['titulo'])for k,z in g['escenas'].items()]
    if args.criterio is not None:return criterio(a,args.criterio)
    if args.nodo:return vincular(datos,nodo(g,args.nodo,j),args.nodo,j)
    excluir=None
    if args.parecidos:
        k=args.parecidos
        exigir(j is not None,'Indicá también --frase')
        nodo(g,k,j,True)
        i=next(ix for ix,f in enumerate(filas)if f[:3]==('operacion',k,j)and f[3].startswith('voz.'))
        origen=vector(b,i);excluir=('operacion',k,j)
    else:origen=codificar(args.pregunta,args.modelo,mod)
    return buscar(datos,origen,args.ambito,args.limite,args.dentro,excluir)

if __name__=='__main__':
    try:print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,zlib.error,StopIteration)as e:
        print('Revisá la consulta o el paquete.',str(e),file=sys.stderr);sys.exit(2)


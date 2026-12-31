"""Índice semántico de ejemplo para Graph RAG. SQLite y vectores E5 int8.
--desde funciona sin modelos. --texto y --crear usan un modelo local ya instalado.
"""
from pathlib import Path
import argparse,hashlib,math,json,os,sqlite3,sys
from array import array
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inferir import RAIZ,CASOS,cargar,Sistema,exigir
MODELO='intfloat/multilingual-e5-small@614241f622f53c4eeff9890bdc4f31cfecc418b3'
PESOS={'tokenizer.json':'0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
       'pesos.onnx':'dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88'}
INDICE=RAIZ/'assets/preguntas.sqlite3'

def firma(p):
    with p.open('rb')as f:
        s=hashlib.sha256()
        for bloque in iter(lambda:f.read(1024*1024),b''):s.update(bloque)
        return s.hexdigest()

def frases(sistemas):
    for caso,d in sistemas.items():
        Sistema(d,d['escenarios']and next(iter(d['escenarios'])))
        for k,n in d['nodos'].items():yield caso,k,n['pregunta']

def codificador(raiz):
    for archivo,h in PESOS.items():
        exigir((raiz/archivo).is_file()and firma(raiz/archivo)==h,'Falta el E5 compatible. Probá con --desde o consultá un nodo con inferir.py.')
    for v in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','RAYON_NUM_THREADS']:os.environ[v]='1'
    try:
        import numpy as np
        from tokenizers import Tokenizer
        import onnxruntime as ort
    except ImportError as e:
        raise ValueError('Para texto nuevo hace falta el intérprete con numpy, onnxruntime y tokenizers.')from e
    ort.disable_telemetry_events()
    tok=Tokenizer.from_file(str(raiz/'tokenizer.json'));tok.enable_truncation(max_length=144)
    so=ort.SessionOptions()
    so.inter_op_num_threads=so.intra_op_num_threads=1
    so.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    so.enable_mem_pattern=so.enable_cpu_mem_arena=False
    for k in ['intra_op','inter_op']:so.add_session_config_entry('session.'+k+'.allow_spinning','0')
    so.add_session_config_entry('session.disable_prepacking','1')
    red=ort.InferenceSession(str(raiz/'pesos.onnx'),sess_options=so,providers=['CPUExecutionProvider'])
    def codificar(texto):
        exigir(0<len(texto.strip())<=600,'Escribí una pregunta breve.')
        f=tok.encode('query: '+texto.strip())
        exigir(not f.overflowing,'La consulta necesita dividirse en partes.')
        entradas={'input_ids':f.ids,'attention_mask':f.attention_mask,'token_type_ids':f.type_ids}
        x={q.name:np.asarray([entradas[q.name]],dtype=np.int64)for q in red.get_inputs()}
        salida=red.run(['last_hidden_state'],x)[0]
        m=x['attention_mask'][...,None].astype('float32')
        vector=((salida*m).sum(axis=1)/np.maximum(m.sum(axis=1),1.))[0]
        norma=np.linalg.norm(vector)
        exigir(vector.shape==(384,)and np.isfinite(vector).all()and norma>1e-8,'El modelo devolvió un vector inválido.')
        return np.rint(vector*(127./norma)).clip(-127,127).astype('int8').tobytes()
    return codificar

def coseno(a,b):
    exigir(len(a)==len(b)==384,'Dimensión distinta de la esperada.')
    x,y=array('b',a),array('b',b)
    normal=math.sqrt(sum(f*f for f in x)*sum(f*f for f in y))
    exigir(normal>0,'Vector vacío.')
    return sum(p*q for p,q in zip(x,y))/normal

def crear(sistemas,marca,modelo,ruta):
    exigir(not ruta.exists()and ruta.suffix=='.sqlite3','Elegí un archivo .sqlite3 nuevo. Se conserva la revisión anterior.')
    encode=codificador(modelo)
    db=sqlite3.connect(':memory:')
    try:
        db.executescript("""
        create table origen(modelo text, casos text, dimension int);
        create table nodo(sistema text, id text, pregunta text, e5 blob check(length(e5)=384),primary key(sistema,id));
        create table relacion(sistema text, salida text, condicion text, regla integer, referencia text);
        """)
        db.execute('insert into origen values(?,?,384)',(MODELO,marca))
        for caso,k,q in frases(sistemas):
            db.execute('insert into nodo values(?,?,?,?)',(caso,k,q,encode(q)))
        for caso,d in sistemas.items():
            for i,r in enumerate(d['reglas']):
                db.executemany('insert into relacion values(?,?,?,?,?)',[(caso,r['entonces'],a,i,r['fuente'])for a in r['si']])
        db.commit();comprobar(db,sistemas,marca)
        contenido=db.serialize()
    finally:db.close()
    ruta.parent.mkdir(exist_ok=True,parents=True)
    with ruta.open('xb')as f:f.write(contenido)
    return dict(modelo=MODELO,indice=ruta.name,bytes=len(contenido),sha256=firma(ruta))

def comprobar(db,sistemas,marca):
    exigir(db.execute('pragma quick_check').fetchone()==('ok',),'El índice no está íntegro.')
    exigir(db.execute('select * from origen').fetchall()==[(MODELO,marca,384)],'Cambió el grafo o el modelo. Creá un índice nuevo.')
    filas=list(db.execute('select sistema,id,pregunta,e5 from nodo'))
    exigir(sorted(x[:3] for x in filas)==sorted(frases(sistemas)),'El contenido del índice no coincide.')
    for *_,x in filas:exigir(abs(coseno(x,x)-1)<1e-6,'Vector inválido.')
    aristas=[(c,r['entonces'],v,i,r['fuente'])for c,d in sistemas.items()for i,r in enumerate(d['reglas'])for v in r['si']]
    exigir(sorted(aristas)==sorted(db.execute('select * from relacion')),'Faltan condiciones del grafo.')
    return dict(modelo=MODELO,dimensiones=384,vectores=len(filas),condiciones=len(aristas),sistemas=len(sistemas))

def consulta(db,sistemas,caso,escenario,vector):
    exigir(caso in sistemas,'Seleccioná un sistema conocido.')
    db.create_function('coseno',2,coseno,deterministic=True)
    candidatos=[dict(meta=k,pregunta=t,coseno=round(d,5)) for k,t,d in db.execute(
       'select id,pregunta,coseno(e5,?) as s from nodo where sistema=? order by s desc,id limit 3',(vector,caso))]
    # La consulta puede parecerse más a una premisa que a la conclusión.
    # Conservar la diferencia y contrastar cada meta en el mismo estado.
    ids=[z['meta']for z in candidatos]
    resultado=Sistema(sistemas[caso],escenario).consultar(ids)
    for candidato,res in zip(candidatos,resultado['respuestas']):
        exigir(candidato['meta']==res['id'],'Discrepancia de identidad.')
        candidato.update(estado=res['estado'],comprobar=res['comprobar'])
    enlaces=sorted({(cond.removeprefix('!'),salida.removeprefix('!'))
                    for cond,salida in db.execute('select condicion,salida from relacion where sistema=?',(caso,))
                    if cond.removeprefix('!')in ids and salida.removeprefix('!')in ids})
    return dict(lectura='Elegí la pregunta que corresponde a la duda. Si ninguna coincide, hace falta otra búsqueda. El resultado de cada una solo rige para esa proposición.',
        estados_distintos=len({z['estado']for z in candidatos})>1,
        conexiones=[dict(premisa=i,meta=j)for i,j in enlaces],
        candidatos=candidatos,comprobacion_por_pregunta=resultado)

def ejecutar():
    p=argparse.ArgumentParser(description='Recuperar preguntas candidatas y verificar sus dependencias.')
    p.add_argument('--caso',default='circuito');p.add_argument('--escenario',default='base')
    p.add_argument('--archivo',type=Path,default=CASOS)
    p.add_argument('--indice',type=Path,default=INDICE)
    p.add_argument('--modelo',type=Path,default=Path.home()/'Documents/Anatomy Astra/Coordinacion/busqueda')
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--crear',type=Path,metavar='NUEVO.sqlite3')
    g.add_argument('--verificar',action='store_true')
    g.add_argument('--desde',metavar='ID')
    g.add_argument('--texto',metavar='PREGUNTA')
    a=p.parse_args()
    marca=firma(a.archivo);datos=cargar(a.archivo)
    exigir(firma(a.archivo)==marca,'El archivo cambió durante la lectura.')
    if a.crear:return crear(datos,marca,a.modelo,a.crear)
    exigir(a.indice.is_file()and a.indice.stat().st_size<=16*1024**2,'Falta el índice pequeño de ejemplos.')
    db=sqlite3.connect(a.indice.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        db.execute('pragma trusted_schema=off');db.execute('pragma query_only=on')
        informe=comprobar(db,datos,marca)
        if a.verificar:return informe
        if a.desde is not None:
            res=db.execute('select e5 from nodo where sistema=? and id=?',(a.caso,a.desde)).fetchone()
            exigir(res is not None,'No se encontró esa pregunta en el sistema.')
            vect=res[0]
        else:vect=codificador(a.modelo)(a.texto)
        return consulta(db,datos,a.caso,a.escenario,vect)
    finally:db.close()

if __name__=='__main__':
    try:print(json.dumps(ejecutar(),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,RecursionError,OSError,AttributeError,sqlite3.Error)as e:
        print('Error de consulta.',str(e),file=sys.stderr)
        sys.exit(2)


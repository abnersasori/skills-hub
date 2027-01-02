"""Localizá una pieza o prepará una ficha para recrearla. Solo lectura, sin servicios externos."""
import argparse
import hashlib
import math
import struct
import json
from pathlib import Path
import sqlite3
import sys
import unicodedata
from contextlib import closing

ROOT=Path(__file__).resolve().parents[1]
BANCO="assets/campo/laminas.sqlite3"
HUELLAS="assets/control.json"
REPAROS="assets/campo/reparos.json"

def archivo(k):
    p=Path(k)
    if str(p.as_posix())!=k or p.drive or p.is_absolute() or '..' in p.parts or ':' in k:
        raise ValueError("Ruta de recurso no válida")
    f=(ROOT/p).resolve(strict=True)
    if ROOT not in f.parents or not f.is_file():
        raise ValueError("Recurso fuera del paquete")
    return f

def cargar(k):
    return json.loads(archivo(k).read_text(encoding="utf-8-sig"))

def huella(k):
    h=hashlib.sha256()
    with archivo(k).open('rb') as src:
        for bloque in iter(lambda:src.read(131072),b''):
            h.update(bloque)
    return h.hexdigest()

def indices():
    return {Path(k).stem:k for k in cargar(HUELLAS) if k.startswith("assets/disecciones/")}

def abrir():
    if huella(BANCO)!=cargar(HUELLAS).get(BANCO):
        raise ValueError("La base de láminas cambió. Comprobá la edición y la procedencia.")
    db=sqlite3.connect(archivo(BANCO).as_uri()+"?mode=ro&immutable=1",uri=True)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA query_only=ON")
    db.execute("PRAGMA trusted_schema=OFF")
    return db

def normal(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.casefold().strip())
                   if not unicodedata.combining(c))

def ficha(db,id_,local):
    id_=id_.strip().lower()
    row=db.execute("SELECT l.datos,o.sha256 FROM lamina l JOIN origen o ON o.id=l.id WHERE l.id=?",(id_,)).fetchone()
    if row is None:
        raise ValueError("Lámina desconocida. Consultá --regiones y --region para localizar su código.")
    d=json.loads(row["datos"])
    def pieza(n):
        z=db.execute('SELECT id,titulo,en,grupo FROM estructura WHERE id=?',(n,)).fetchone()
        if not z:raise ValueError("Falta una pieza citada por "+id_)
        return dict(z)
    fuente={k:d.get(k) for k in ("autor","anio","obra","figura","doi","url","licencia","url_licencia","original")}
    fuente.update(archivo=local.get(id_),sha256=row['sha256'],tamano_px=[d["w"],d["h"]])
    if not fuente["archivo"]:fuente["acceso"]="Ver la publicación. Imagen no incluida en este ZIP."
    marca=None
    if d["marca"]:
        x,y,r=d["marca"]
        marca=dict(x=x,y=y,radio_orientativo=r,origen="esquina superior izquierda de la figura completa",
               centro_px_aproximado=[round(x*(d["w"]-1)),round(y*(d["h"]-1))])
    campos=("01 Tórax abierto","02 Pared torácica","03 Coronaria","04 Puente")
    n=d['estacion']
    acceso=dict(nodo="campo:"+str(n),boton=campos[n]) if 0<=n<len(campos) else None
    return dict(id=id_,vista_principal_de_campo=acceso,titulo=d["titulo"],region=d["region"],tecnica=d["tipo"],pieza_del_atlas=pieza(d["pieza"]),
        vecinos_de_contexto=[pieza(n) for n in d['vecinos']],fuente=fuente,
        punto_de_lectura=marca,guia_de_posicion="centro aproximado" if marca else "Usá la pista textual. Sin marcador numérico documentado.",
        pista=d["pista"],relacion=d["relacion"],limite=d["limite"],
        comparar=d["pares"],camara_del_atlas=dict(giro=d["giro"],elevacion=d["elevacion"],
            aviso="Vista inicial en Astra. No da posición de la cámara de la fotografía ni escala física."),
        abrir_en_astra="diseccion "+id_)

def plantilla(datos,ejemplos):
    ejemplo=ejemplos["casos"].get(datos["id"])
    return dict(formato="Anatomy Astra / revisión visual / 1",
        estado="borrador",referencia=datos,metodo_de_lectura=ejemplos["metodo"],ejemplo_de_lectura=ejemplo,
        duda=None,escena=dict(version=None,id_pieza=datos['pieza_del_atlas']['id'],lado_paciente=None,
           cara_observada=None,ejes=None,estado_antes_o_despues=None,donante_o_caso_publicado=None,
           vinculo_con_Astra="comparación anatómica sin registro espacial demostrado"),
        evidencia=dict(observado=[],oculto=[],retirado_o_desplazado=[],estimado=[],contradicciones=[],
           foto_de_contexto=None,vista_independiente=None,calibracion_y_unidad=None),
        reconstruccion=dict(apoyo=None,entrada=None,salida=None,ramas=[],capas_de_profundo_a_superficial=[],
           anclas_3d=[],reparo_excluido_del_ajuste=None,camara_guardada=None,mascaras_visibles=[],
           estado_del_tejido=None,datos_de_material_medidos=[],decisiones_artisticas=[]),
        validacion=dict(perfil=None,contacto=None,cambio_de_luz=None,retorno_atlas_campo=None,
             identidad_al_girar=None,prueba_sin_rotulos=None,otro_ejemplar=None,errores=[],dato_que_falta=None,
             revisor=None,conclusion=None),
        grafo=dict(origen="pieza:"+str(datos["pieza_del_atlas"]["id"]),verbo=None,destino=None,
             fuente="lamina:"+datos['id'],condicion=None,revision="pendiente"))

def vectores(db,todos=False):
    # Lector de esta edición de sqlite-vec. Verificado contra la tabla virtual vec0.
    # El SHA evita suponer el mismo diseño de almacenamiento en otra revisión.
    if huella(BANCO)!="880f3da3afd2809dd72b061ef777cf346d9ac5f2f5aac0eccd36a7f51c4831a9":
        raise ValueError("Edición de vectores distinta. Revalidá la lectura con sqlite-vec.")
    consulta="""SELECT p.clave,p.tarjeta,substr(v.vectors,1+384*r.chunk_offset,384) AS datos
                 FROM pasaje p JOIN busqueda_e5_rowids r ON r.rowid=p.clave
                 JOIN busqueda_e5_vector_chunks00 v ON v.rowid=r.chunk_id
                 WHERE ?=1 OR p.tipo='figura' ORDER BY p.clave"""
    x={r['clave'] if todos else r['tarjeta']:struct.unpack('384b',r['datos'])
       for r in db.execute(consulta,(int(todos),))}
    if len(x)!=(381 if todos else 115) or not all(any(f)for f in x.values()):
        raise ValueError("Faltan vectores o son nulos.")
    return x

def similares(db,id_,local):
    d=ficha(db,id_,local)
    vec=vectores(db)
    a=vec[d['id']]
    def cos(b):
        return sum(i*j for i,j in zip(a,b))/math.sqrt(sum(i*i for i in a)*sum(j*j for j in b))
    orden=sorted(((cos(b),k) for k,b in vec.items() if k!=d['id']),key=lambda t:(-t[0],t[1]))
    vecinos=[]
    for puntaje,k in orden[:5]:
        z=ficha(db,k,local)
        vecinos.append(dict(id=k,titulo=z['titulo'],pieza=z['pieza_del_atlas']['id'],
            coseno=round(puntaje,5),tambien_en_seleccion_editorial=k in d['comparar'],
            limite=z['limite'],archivo=local.get(k),fuente=z['fuente']['url']))
    return dict(semilla=d['id'],modelo="intfloat/multilingual-e5-small",dimensiones=384,
        consulta="Similitud entre las descripciones de las figuras sin descargar pesos.",
        limite="No analiza píxeles ni confirma lado, identidad de caso o conexión. Contrastá el resultado con el pie de figura.",
        seleccion_editorial=d['comparar'],vecinos_por_descripcion=vecinos)

def verificar(db,local):
    hashes=cargar(HUELLAS)
    for k,h in hashes.items():
        if huella(k)!=h:raise ValueError("Recurso modificado "+k)
    if db.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('Base inválida')
    esperados={'lamina':115,'origen':115,'estructura':2248,'arista':3664,'pasaje':381,'busqueda_e5_rowids':381,'tarea':9}
    for t,n in esperados.items():
        if db.execute("SELECT count(*) FROM "+t).fetchone()[0]!=n:raise ValueError('Revisar '+t)
    lam={q[0] for q in db.execute("SELECT id FROM lamina")}
    if len(local)!=19 or set(local)-lam:raise ValueError("Selección de imágenes incompleta")
    for id_ in sorted(lam):
        d=ficha(db,id_,local)
        a=d['fuente']
        x=d['punto_de_lectura']
        if (x is None)!=(id_ in ('to11','to19')):raise ValueError('Cambio en el catálogo de marcadores '+id_)
        if x and not (0<=x['x']<=1 and 0<=x['y']<=1 and x['radio_orientativo']>0):
            raise ValueError('Zona sin localizar '+id_)
        if set(d['comparar'])-lam or not (a['url'] and a['licencia'] and a['autor']):raise ValueError('Revisar la procedencia de '+id_)
        if a['archivo'] and huella(a['archivo'])!=a['sha256']:raise ValueError('Imagen diferente del original '+id_)
    vectores(db,True)
    if set(vectores(db))!=lam:raise ValueError("Falta la descripción vectorizada de una figura.")
    ejemplos=cargar(REPAROS)['casos']
    for k,t in ejemplos.items():
        if k not in local or not t['pregunta'] or not t['reservar']:raise ValueError('Falta el control '+k)
        puntos=t["puntos"]
        if len(puntos)<3 or not all(0<=x<=1 and 0<=y<=1 for _,x,y in puntos):
            raise ValueError('Revisar indicios visuales '+k)
    return dict(estado='correcto',archivos_comprobados=len(hashes),figuras_locales=len(local),
        ejercicios_con_reparos=len(ejemplos),tablas=esperados,
        limite='Control de integridad y coherencia interna de esta edición. No valida exactitud clínica ni la identidad del emisor.')

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    g=arg.add_mutually_exclusive_group(required=True)
    for k in ('regiones','verificar','lista'):g.add_argument('--'+k,action='store_true')
    for k in ('region','ficha','plantilla','similares'):g.add_argument('--'+k)
    g.add_argument('--pieza',type=int,help='Identificador principal de la pieza en Astra.')
    a=arg.parse_args()
    local=indices()
    with closing(abrir()) as db:
        if a.verificar:d=verificar(db,local)
        elif a.regiones:d={r[0]:r[1] for r in db.execute("SELECT region,count(*) FROM lamina GROUP BY region ORDER BY region")}
        elif a.similares is not None:d=similares(db,a.similares,local)
        elif a.ficha is not None:d=ficha(db,a.ficha,local)
        elif a.plantilla is not None:d=plantilla(ficha(db,a.plantilla,local),cargar(REPAROS))
        else:
            d=[]
            for row in db.execute('SELECT id,titulo,region,pieza FROM lamina ORDER BY region,id'):
                if a.region is not None and normal(a.region)!=normal(row['region']):continue
                if a.pieza is not None and a.pieza!=row['pieza']:continue
                d.append(dict(**dict(row),archivo=local.get(row["id"])))
            if not d:arg.error("No hay una lámina principal con ese filtro. Probá --regiones o --lista.")
    print(json.dumps(d,ensure_ascii=False,indent=2))
if __name__=='__main__':
    try:main()
    except (sqlite3.Error,ValueError,OSError,KeyError)as e:sys.exit("No se pudo leer el paquete. "+str(e))

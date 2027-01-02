"""Consulta local, sin red ni escrituras. Python 3.10+. El modelo E5 solo hace falta para texto nuevo."""
from pathlib import Path
from collections import defaultdict, Counter
from array import array
import re,argparse,base64,hashlib,json,math,os,sys,zlib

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

def _matriz(vec,filas):
    exigir(vec['tipo']=='int8' and vec['d']==384 and vec['filas']==filas,'Codificación incompatible')
    d=zlib.decompressobj()
    raw=d.decompress(base64.b64decode(vec.pop('datos'),validate=True),filas*384+1)
    exigir(len(raw)==filas*384 and d.eof and not d.unused_data and hashlib.sha256(raw).hexdigest()==vec['sha256'],'Datos vectoriales incompletos')
    return raw

def cargar():
    huella=leer(RAIZ/'assets/huellas.json')
    archivos=('references/criterios.json','references/grafo.json','references/pasajes.json','assets/e5.json',
              'references/borde.json','assets/e5_borde.json','references/pared.json','assets/e5_pared.json')
    exigir(huella['version']==2 and set(huella['archivos'])==set(archivos),'Paquete incompatible')
    for item in archivos:comprobar_archivo(RAIZ/item,huella['archivos'][item])
    autor,g,clases,vec,borde,extra,pared,matriz=[leer(RAIZ/k)for k in archivos]
    raw=_matriz(vec,3706)
    asociaciones=[('criterio',fila[1],None,fila[2])for fila in autor['pasajes']]
    asociaciones.extend(('operacion',p[1],p[2],p[3])for p in clases)
    exigir(len(asociaciones)==3706,'Faltan asociaciones')
    g['_cuaderno']=vec['cuaderno']
    g['_banco_aula']=vec['banco_aula']
    g['_observaciones']=vec['observaciones']
    exigir(g['aula']['e5']==vec['origen_ordenacion'] and hashlib.sha256(raw[len(autor['pasajes'])*384:]).hexdigest()==vec['huella_pasajes_de_escenas'],'Las voces cambiaron desde la creación del mapa.')
    nuevos=_matriz(extra,125)
    _incorporar_borde(g,borde,huella,extra,vec['modelo'],nuevos)
    for i,j,campo,texto in borde['pasajes']:
        campo='voz.0' if campo=='voz' else 'borde.'+campo
        clases.append([len(clases)+1,'borde',j,campo,texto])
        asociaciones.append(('operacion','borde',j,campo))
    raw_pared=_matriz(matriz,180)
    _incorporar_pared(g,pared,huella,matriz,vec['modelo'],raw_pared,nuevos)
    vinculados={i:(k,j) for i,k,j,_,_ in pared['conexiones']}
    for i,j,campo,texto in pared['pasajes']:
        k,n=vinculados.get(j,('pared',j))
        campo='voz.0' if campo=='voz' else 'pared.'+campo
        clases.append([len(clases)+1,k,n,campo,texto])
        asociaciones.append(('operacion',k,n,campo))
    return autor,g,clases,vec['modelo'],raw+nuevos+raw_pared,asociaciones

def _incorporar_pared(g,b,huella,extra,modelo,raw,raw_borde):
    """Lee las 22 vistas y agrega el grafo de estudio conservando las dos revisiones previas."""
    previo=g['aula']
    libro=b['leccion']
    planos=libro['planos']
    aula=b['aula']
    exigir(b['version']==1 and libro['id']=='pared' and libro['version']=='1.0' and
           b['indice_anterior']==previo['banco'] and b['base_sha256']==huella['bases_sha256']['pared']
           and extra['referencias_sha256']==huella['archivos']['references/pared.json']
           and all(extra[k]==modelo[k]==huella[k] for k in ('modelo','revision')),'El banco de la pared no corresponde a esta edición.')
    t=libro['inicio']+[libro['duracion']]
    exigir(len(planos)==len(aula['preguntas'])==22 and len(t)==23 and t[0]==0 and libro['frames']==7218
           and t[-1]==7218/24 and all(0<=i<j and i==round(i*24)/24 for i,j in zip(t,t[1:])),
           'Intervalos de la pared incompletos.')
    exigir(len(b['aristas'])==110 and len(b['pasajes'])==180 and len(raw)==180*384,
           'Grafo de la pared o matriz de lectura incompletos.')
    ramas=[[j for i,tipo,k,j,_ in b['aristas']if n==i and tipo=='observacion']for n in range(22)]
    entradas={c['ruta']:c['items'][1]-230 for c in aula['contextos'] if not c['ruta'].startswith('pared/')}
    fuente=dict(p=planos,r=ramas,entrada=entradas,d=[t[1:]for t in b['pasajes']],banco=previo['banco'])
    exigir(hashlib.sha256(json.dumps(fuente,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==aula['banco'],
           'Los datos de la pared no reproducen la firma del índice.')
    h=hashlib.sha256()
    for _,v in g['_banco_aula']['items']:h.update(base64.b64decode(v,validate=True))
    for j in range(25):h.update(vector(raw_borde,5*j))
    exigir(h.hexdigest()==previo['e5'],'Faltan vectores de la edición previa.')
    for j in range(22):
        indices=[u-1 for u,i,tipo,_ in b['pasajes']if i==j and tipo=='pregunta']
        exigir(len(indices)==1,'Falta el ancla de la pregunta.')
        h.update(vector(raw,indices[0]))
    exigir(h.hexdigest()==aula['e5'],'La matriz de preguntas está desordenada.')
    g['_aula_borde']=previo
    g['_pared']=b
    contextos={x['ruta']:x for x in previo['contextos']}
    for c in aula['contextos']:contextos[c['ruta']]=c
    g['aula']=dict(aula,preguntas=previo['preguntas']+aula['preguntas'],contextos=list(contextos.values()))
    def sello(x,**formato):
        return hashlib.sha256((json.dumps(x,ensure_ascii=False,allow_nan=False,**formato)+'\n').encode()).hexdigest()
    exigir(sello(g['aula'],separators=(',',':'))==b['origenes']['preguntas43.json'] and
           sello(libro,indent=1)==b['origenes']['pared.json'],'El banco y las voces de pared difieren del original.')
    fuentes=list(dict.fromkeys((p['fuente'],p['url'])for p in planos))
    g['escenas']['pared']=dict(orden=53,titulo=libro['titulo'],pregunta=aula['preguntas'][0]['pregunta'],
        entrada='Pared anterior del tórax',instrumento=planos[0]['pista'],resultado=planos[0]['lectura'],
        limite='Distinguir la geometría del atlas, las partes modeladas y la evidencia publicada.',
        anclas=[dict(id=506,nombre='Esternón'),dict(id=893,nombre='Torácica interna izquierda'),dict(id=884,nombre='Torácica interna derecha')],
        vinculo='bypass mamaria',referencias=[dict(nombre=n,url=u)for n,u in fuentes])
    g['entidades'].append(['bypass pared','vista',libro['titulo'],'bypass pared',None])
    for i,(p,q)in enumerate(zip(planos,aula['preguntas'])):
        f=dict(nombre=p['titulo'],texto=p['pista'],inicio=t[i],fin=t[i+1],
            duda=q['pregunta'],observacion=p['lectura'],limite=p['limite'],fuentes=[p['url']],metodo=p['fuente'],
            identidad=p['id'],tema=libro['grupos'][p['grupo']],campo=b['pasajes'][5*i+2][3],evidencia=b['pasajes'][5*i+3][3],
            geometria=next(v for _,j,k,v in b['pasajes']if j==i and k=='geometría'),
            funcion=next(v for _,j,k,v in b['pasajes']if j==i and k=='función'))
        if p['figura']:
            f['figura']=dict(b['imagenes'][str(p['figura'])],numero=p['figura'],relacion='Referencia publicada independiente')
        g['frases'].append(['pared',i,p['voz'],None,None])
        g['clases'].append(['pared',i,f])
        g['entidades'].append(['leccion/pared/'+str(i),'observacion',p['titulo'],None,None])
    nodos={n[0]:i for i,n in enumerate(g['entidades'])}
    for i,tipo,k,j,lectura in b['aristas']:
        destino='leccion/'+k+'/'+str(j)
        if destino not in nodos:destino='bypass '+k
        g['aristas'].append([nodos['leccion/pared/'+str(i)],nodos[destino],tipo,j,lectura])
        g['destinos'].append(['pared',i,k,j])


def _verificar_pared(g):
    datos=g['_pared']
    historia=g['_aula_borde']
    mapa=_opciones_f4(g)
    planos=datos['leccion']['planos']
    previo={c['ruta']:c for c in historia['contextos']}
    exigir(len(previo)==613 and len(datos['aula']['contextos'])==84,'Faltan conexiones de la pared.')
    n=0
    for c in datos['aula']['contextos']:
        ant=previo.get(c['ruta'])
        if ant:
            exigir(c['tipos'][1]=='enlace' and 230<=c['items'][1]<252 and
                all(c[k][:1]+c[k][2:]==ant[k]for k in ('items','tipos')),'Se perdió una pregunta anterior.')
            n+=1
        else:
            exigir(c['ruta'].startswith('pared/') and c['tipos'][:4]==['guia']*4,'Guía de pared incompleta.')
    exigir(n==62 and len(datos['imagenes'])==4,'Faltan figuras o entradas al capítulo.')
    for i,item in enumerate(_reloj_clase(g,'pared')):
        t=planos[i]
        q=datos['aula']['preguntas'][i]
        exigir((q['escena'],q['frase'],q['nombre'],q['porque'])==('pared',i,t['titulo'],t['lectura']) and
               _tiempo_clase(g,'pared',item['minuto'])==('pared',i) and t['url'].startswith('https://') and
               edicion(g,'pared',i)is None,'Reloj o identidad de la pared en conflicto.')
        enlaces=[(c,k,j,txt) for z,c,k,j,txt in datos['aristas']if z==i]
        filas=[('referencia',t['destino'],t['local'],t['lectura'])]
        filas.extend(('observacion',k,j,planos[j]['lectura']) for k,j in mapa['pared',i]if k=='pared'and i!=j)
        exigir(filas==enlaces and len(filas)==5,'La guía de la pared y F4 no coinciden.')
    exigir({(i,k,j)for i,k,j,_,_ in datos['conexiones']}=={(101,'borde',21),(102,'borde',22)},'Falta una conexión de hemostasia.')
    return dict(marcas_de_pared=22,vectores_de_pared=180,aristas_de_pared=110,entradas_a_pared=n,
                comparaciones=sum(bool(p['figura'])for p in planos),figuras=len(datos['imagenes']),relaciones_con_borde=2)



def _incorporar_borde(g,b,huella,extra,modelo,raw):
    """Unir los índices en memoria. Los índices de frase son internos, desde cero."""
    libro=b['leccion']
    aula=b['aula']
    previo=g['aula']
    exigir(b['version']==1 and libro['id']=='borde' and libro['version']=='1.0' and
           b['indice_anterior']==previo['banco'] and b['base_sha256']==huella['bases_sha256']['borde']
           and extra['referencias_sha256']==huella['archivos']['references/borde.json'],
           'El suplemento pertenece a otra edición.')
    exigir(all(huella[k]==modelo[k]==extra[k]==g['_banco_aula'][k] for k in ('modelo','revision'))
           and aula['revision']==previo['revision']==extra['revision'] and extra['prefijo']=='passage: ',
           'El suplemento usa otro codificador.')
    planos=libro['planos']
    tiempos=libro['inicio']+[libro['duracion']]
    exigir(len(planos)==len(aula['preguntas'])==25 and len(tiempos)==26 and tiempos[0]==0 and
           libro['frames']==6647 and tiempos[-1]==6647/24 and
           all(0<=t<u and t==round(t*24)/24 for t,u in zip(tiempos,tiempos[1:])), 'Reloj de borde incorrecto.')
    campos=('pregunta','voz','campo','evidencia','orientacion')
    exigir([(n,j,c) for n,j,c,t in b['pasajes'] if t.strip()]==
           [(5*i+h+1,i,c) for i in range(25) for h,c in enumerate(campos)],'Pasajes sin correspondencia.')
    # Reproducir la firma de autoría de la base, con los 125 textos en el
    # orden de los vectores y las cuatro observaciones en orden de pantalla.
    ramas=[[z for i,t,k,z,_ in b['aristas'] if i==j and t=='observacion']for j in range(25)]
    entradas={c['ruta']:c['items'][1]-205 for c in aula['contextos'] if not c['ruta'].startswith('borde/')}
    fuente=dict(p=planos,r=ramas,entrada=entradas,d=[t[1:]for t in b['pasajes']])
    exigir(hashlib.sha256(json.dumps(fuente,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==aula['banco'],
           'Cambió una ficha, una ruta o la asociación de un pasaje.')
    # Las primeras 205 preguntas tienen vectores query. Las 25 nuevas reutilizan
    # el vector passage del texto pregunta + lectura. No se vuelven a codificar.
    matriz=hashlib.sha256()
    for _,v in g['_banco_aula']['items']:matriz.update(base64.b64decode(v,validate=True))
    for j in range(25):matriz.update(vector(raw,5*j))
    exigir(matriz.hexdigest()==aula['e5'],'El orden de las preguntas cambió.')
    contextos={x['ruta']:x for x in previo['contextos']}
    for c in aula['contextos']:contextos[c['ruta']]=c
    g['_aula_anterior']=previo
    g['aula']=dict(aula,preguntas=previo['preguntas']+aula['preguntas'],contextos=list(contextos.values()))
    # Las huellas de origen se calculan con el formato exacto de publicación.
    def sello(x,**formato):
        return hashlib.sha256((json.dumps(x,ensure_ascii=False,allow_nan=False,**formato)+'\n').encode()).hexdigest()
    exigir(sello(g['aula'],separators=(',',':'))==b['origenes']['preguntas42.json'] and
           sello(libro,indent=1)==b['origenes']['borde.json'],'El banco o las voces no reproducen la edición de origen.')
    g['_borde']=b
    limite='Vista anatómica simulada. Las imágenes de laboratorio tienen otra procedencia.'
    fuentes=list(dict.fromkeys((p['fuente'],p['url'])for p in planos))
    g['escenas']['borde']=dict(orden=52,titulo=libro['titulo'],pregunta=aula['preguntas'][0]['pregunta'],
        entrada='Borde de la piel sobre el esternón',instrumento=planos[0]['pista'],resultado=planos[0]['lectura'],
        limite=limite,anclas=[dict(id=libro['ancla']['superficie'],nombre='Piel'),
        dict(id=libro['ancla']['hueso'],nombre='Cuerpo del esternón')],vinculo='bypass incision',
        referencias=[dict(nombre=n,url=u)for n,u in fuentes])
    g['entidades'].append(['bypass borde','vista',libro['titulo'],'bypass borde',None])
    for i,(p,q) in enumerate(zip(planos,aula['preguntas'])):
        f=dict(nombre=p['titulo'],texto=p['pista'],inicio=tiempos[i],fin=tiempos[i+1],
               duda=q['pregunta'],observacion=p['lectura'],limite=p['limite'] or limite,
               fuentes=[p['url']],metodo=p['fuente'],identidad=p['id'],tema=libro['grupos'][p['grupo']][1],
               campo=b['pasajes'][5*i+2][3],evidencia=b['pasajes'][5*i+3][3])
        if 15<=i<=19:
            f['fuentes'].append('https://ohiomedical.com/wp-content/uploads/Principles-of-Vacuum-Clinical-Application-in-the-Hospital-Environment-SOT645.pdf#page=19')
            f['equipo']={'entrada':'líquido de la herida','depósito':'recipiente convencional','salida':'aire hacia vacío',
                         'limite':'El nivel es ilustrativo. No se representa reinfusión.'}
        g['frases'].append(['borde',i,p['voz'],None,None])
        g['clases'].append(['borde',i,f])
        g['entidades'].append(['leccion/borde/'+str(i),'observacion',p['titulo'],None,None])
    nodos={n[0]:i for i,n in enumerate(g['entidades'])}
    for i,tipo,k,j,lectura in b['aristas']:
        # Incisión solo posee un nodo de escena. El destino conserva siempre la frase.
        objetivo='bypass incision' if k=='incision' else 'leccion/'+k+'/'+str(j)
        g['aristas'].append([nodos['leccion/borde/'+str(i)],nodos[objetivo],tipo,j,lectura])
        g['destinos'].append(['borde',i,k,j])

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
 'ecoguia':(277,274),'quirofano':(290,358),'trayecto':(300,302),'piel':(375,377),'borde':(386,398),'pared':(401,415)}
# Marcas públicas desde 1, incluidas ambas puntas. Enlaces de autor, nunca atribuidos al artículo médico.
DETALLE={
 'pared':[(1,1,401,403),(2,2,402,412),(3,4,403,406),(5,6,405,407),(7,7,404,412),
          (8,8,402,409),(9,10,408,410),(11,12,406,413),(13,13,408,405),(14,15,403,405),
          (16,16,410,407),(17,18,411,415),(19,20,404,411),(21,21,410,413),(22,22,414,415)],
 'borde':[(1,2,387,392),(3,4,388,386),(5,6,396,389),(7,10,397,391),(11,12,396,377),
          (13,15,393,389),(16,17,395,377),(18,20,378,398),(21,23,393,379),(24,25,390,394)],
 'piel':[(1,3,375,374),(4,9,376,375),(10,13,375,377),(14,16,379,380),(17,21,377,378),(22,24,375,378),(25,26,375,373)],
 'trayecto':[(1,1,302,298),(2,4,303,347),(5,6,298,300),(7,8,300,298),(9,11,299,301),
             (12,15,300,299),(16,17,303,300),(18,19,304,303),(20,22,241,304),(23,23,302,301)],
 'quirofano':[(1,8,347,348),(9,10,275,347),(11,16,343,261),(17,20,265,239),(21,25,283,284),(26,31,286,287),
              (32,40,290,285),(41,44,284,286),(45,48,349,287),(49,51,244,287),(52,54,290,245),(55,60,245,288),
              (61,66,245,353),(67,72,235,239),(73,79,289,273),(80,81,354,351)]}

# La orientación se asocia con planos, en ambos sentidos. Los índices de las claves de la derecha son de usuario.
ORIENTACION={416:(14,17,18,22),417:(2,14,18,22),418:(2,3,14,22),419:(4,6),420:(2,4,14,18,22),
             421:(2,14),422:(18,21,22),423:(2,10,18,22),424:(6,9,10,15,16,17),425:(17,18,19,20,21,22),
             426:(20,21,22),427:(2,10,14,18,22),428:(1,14,18,19,20,21,22),429:(7,8,12,21,22),430:(2,14,18,22),431:(1,7,8,22)}

def notas(k,j):
    if j is not None and k in DETALLE:
        v=next((p,q)for inicio,fin,p,q in DETALLE[k]if inicio<=j+1<=fin)
        if k=='pared':return v+tuple(i for i,vistas in ORIENTACION.items()if j+1 in vistas)
        return v
    return CORRESPONDENCIA[k]

def tiempo(g,momento):
    p=re.fullmatch(r'(?:00:([0-9]{2})|([0-9]{1,2})):([0-5][0-9])(?:[.,]([0-9]{1,3}))?',momento)
    exigir(p,'Usá M:SS o MM:SS.mmm de la edición integrada.')
    fraccion=p[4]
    ms=(60*int(p[1] or p[2])+int(p[3]))*1000+int((fraccion or '').ljust(3,'0'))
    ed=g['edicion']
    exigir(ms<ed['duracion_ms'],'Esa marca excede la edición integrada.')
    for inicio,k,j,_ in reversed(ed['entradas']):
        if (inicio if fraccion else ((inicio+500)//1000)*1000)<=ms:return k,j
    raise ValueError('La película aún no empezó.')

def edicion(g,k,j):
    ed=g['edicion']
    for ms,escena,i,c in ed['entradas']:
        if escena==k and (j is None or i==j):
            marca=f'{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
            return dict(titulo=ed['titulo'],capitulo=c,nombre=ed['capitulos'][c-1],desde=marca,frase=i+1,abrir='bypass '+marca)
    return None

def vincular(datos,r,k,j):
    r['edicion_integrada']=edicion(datos[1],k,j)
    r['medio']=_medio(datos[1],k,j)
    if k=='pared' and j is not None:
        x=leer(RAIZ/'assets/montaje.json')['vistas'][j]
        def reloj(f):
            ms=(f*1000+12)//24
            return f'{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
        r['ediciones_07']={'Las arterias de la pared torácica':reloj(x['pared']),'Del tórax al corazón':reloj(x['completa'])}
    filas={t[0]:t for t in datos[0]['citas']}
    r['criterios_de_edicion']=[dict(id=i,criterio=filas[i][-1],origen=filas[i][1],linea=filas[i][3]) for i in notas(k,j)]
    return r

def escenas_de(i):
    salida=[]
    if i in ORIENTACION:
        salida.append(dict(comando='bypass pared',tramos=[dict(abrir=ancla('pared',n-1),hasta=n)for n in ORIENTACION[i]]))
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
    exigir(len(nodos)==len(g['entidades'])==1378 and len(g['aristas'])==3572 and len(citas)==431 and len(a['miembros'])==286 and len(a['pasajes'])==564,'Inventarios parciales')
    exigir(len(ids)==54 and len(frases)==len(g['frases'])==634 and len(clases)==len(g['clases'])==204 and clases<=frases,'Faltan lecciones')
    exigir(len(g['destinos'])==456 and len(filas)==4011 and len(b)==4011*384,'Faltan vectores o destinos.')
    ed=g['edicion']
    entradas=ed['entradas']
    indices={(k,j)for _,k,j,_ in entradas}
    exigir(len(entradas)==len(indices)==332 and indices<=frases,'Índice de película incompleto')
    exigir(entradas[0][0]==0 and entradas[-1][0]<ed['duracion_ms']==2512417,'Duración incorrecta')
    exigir(len(ed['capitulos'])==45 and sorted(set(q[3]for q in entradas))==list(range(1,46)),'Faltan capítulos')
    exigir(all(x[0]+1000<y[0] and x[3]<=y[3]for x,y in zip(entradas,entradas[1:])),'Reloj desordenado')
    exigir(all(tiempo(g,edicion(g,k,j)['desde'])==(k,j)for k,j in indices),'Error de retorno al vídeo')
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
    exigir(set(ORIENTACION)==set(range(416,432)) and all(k in citas and all(1<=n<=22 and k in notas('pared',n-1) for n in vs)for k,vs in ORIENTACION.items()),'Falta un vínculo de orientación.')
    mont=leer(RAIZ/'assets/montaje.json')
    exigir(len(mont['vistas'])==22 and len(mont['completa']['citas'])==433,'Falta un pasaje del montaje 07.')
    for t in mont['completa']['citas']:
        clave=t[3].split()[1]
        exigir((clave,int(t[4])-1) in frases,'Destino desconocido en el montaje completo '+t[3]+' / '+t[4])
    reloj,puntos=_mapa_pelicula(g)
    return dict(vinculos_de_orientacion=sum(map(len,ORIENTACION.values())),subtitulos_completa=433,**verificar_aula(g),puntos_de_lectura=len(puntos),preguntas_de_video=sum(len(v['preguntas'])for v in puntos.values()),capitulos_integrados=len(ed["capitulos"]),instantes=len(entradas),modelo=modelo['modelo'],vectores=len(filas),dimensiones=384,escenas=len(ids),frases=len(frases),entidades=len(nodos),relaciones=len(g['aristas']),destinos_docentes=len(g['destinos']),citas=len(citas),temas=len(a['casos']),escenas_con_criterios=len(CORRESPONDENCIA),frases_con_criterios_propios=sum(len([x for x in frases if x[0]==k])for k in DETALLE))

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
    return 'bypass '+k+(' '+str(j+1) if j is not None and k in ('quirofano','trayecto','ecoguia','piel','borde','pared') else '')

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
        if k=='incision' and 'omite sangre' in r['limite']:
            r['limite']='El detalle ilustra el sangrado de la piel. El tamaño de la gota y el tiempo de apertura son didácticos. La incisión del hueso corresponde a otro paso.'
        r['vecinos']=[dict(vinculo=t,nodo=g['entidades'][v][0],nombre=g['entidades'][v][2])for u,v,t,_,_ in g['aristas'] if g['entidades'][u][0]=='bypass '+k and t in ('rama','ancla','fundamento','siguiente','anterior')][:12]
        if j is None:r['frases']=[(i+1,x)for i,x in frases.items()]
    if k=='incision' and j==1:
        r['al_final_de_la_frase']=dict(modo='Automático',destino='bypass borde 4',siguiente='bypass esternon',
            pista='El centro del círculo sigue en la primera gota. En paso a paso, B abre la ampliación desde el inicio.')
    if k in ('borde','pared') and j is not None:
        f=r['ficha']
        libro=g['_'+k]['leccion']
        p=libro['planos'][j]
        r.update(pregunta=f['duda'],limite=f['limite'],instrumento=f['texto'],resultado=f['observacion'],
                 fuentes=[dict(nombre=f['metodo'],url=p['url'])],
                 procedencia=dict(id=f['identidad'],documento='operacion/'+k+'.json',version=libro['version'],
                                   huella=g['aula']['banco'],ancla=libro['ancla']))
        if k=='pared':
            r.update(geometria=f['geometria'],funcion=f['funcion'],visible=f['campo'],evidencia=f['evidencia'])
            if 'figura' in f:r['figura']=f['figura']
        if 'equipo' in f:
            r['fuentes'].append(dict(nombre='Recipiente de aspiración · Ohio Medical',url=f['fuentes'][1]))
            r['equipo']=f['equipo']
        # La referencia es una lectura aparte. Solo las cuatro observaciones son filas de F4.
        r['conexiones']=[]
        for i,tipo,t,z,lectura in g['_'+k]['aristas']:
            if i!=j:continue
            ed=edicion(g,t,z)
            enlace=dict(tipo=tipo,escena=t,frase=z+1,abrir=ed['abrir'] if ed else ancla(t,z),
                        titulo=g['escenas'][t]['titulo'],lectura=lectura,medio=_medio(g,t,z))
            if tipo=='observacion':
                enlace.update(fila_f4=1+sum(x['tipo']=='observacion' for x in r['conexiones']),titulo=libro['planos'][z]['titulo'])
            r['conexiones'].append(enlace)
            if tipo=='referencia':r['vinculo']=enlace['abrir']
        r.pop('vecinos',None)
    if not r.get('ficha',{}).get('fuentes'):r['fuentes']=n['referencias'][:2 if breve else None]
    return r

def vector(b,i):return b[384*i:384*(i+1)]

def buscar(datos,consulta,ambito,n,solo,excluir=None):
    a,g,_,_,b,filas=datos
    orig=consulta if isinstance(consulta,list) else array('b',consulta)
    norma=math.sqrt(sum(x*x for x in orig))
    exigir(norma>0 and len(orig)==384,'Pregunta sin representación')
    mejores={}
    for i,(amb,k,j,campo)in enumerate(filas):
        if ambito!='todo'and ambito!=amb or solo and k!=solo or (amb,k,j)==excluir:continue
        if not solo and excluir==('operacion',k,None):continue
        v=array('b',vector(b,i))
        score=sum(p*q for p,q in zip(orig,v))/(norma*math.sqrt(sum(q*q for q in v)))
        clave=(amb,k,j)
        if clave not in mejores or mejores[clave][0]<score:mejores[clave]=(score,campo)
    salida=[]
    if solo and excluir is None and ambito in ('operacion','todo'):
        # Los vectores de las observaciones solo intervienen si el lector acota
        # explícitamente la consulta a una escena. Mantener las voces y sus fuentes.
        for nombre,idx,texto0,raw in g['_observaciones']['datos']:
            if nombre!=solo:continue
            v=array('b',base64.b64decode(raw,validate=True))
            score=sum(p*q for p,q in zip(orig,v))/(norma*math.sqrt(sum(q*q for q in v)))
            clave=('operacion',nombre,idx)
            if clave not in mejores or mejores[clave][0]<score:mejores[clave]=(score,'observacion')
    for (amb,k,j),(score,campo) in sorted(mejores.items(),key=lambda par:-par[1][0])[:n]:
        registro=vincular(datos,nodo(g,k,j,True),k,j)if amb=='operacion'else criterio(a,k)
        salida.append(dict(ambito=amb,coseno=round(score,5),campo=campo,**registro))
    return salida

from array import array as _CineArray
import math as _cine_math, base64 as _cine64, hashlib as _cine_sha, json as _cine_json

def _cine_sello(datos):
    return _cine_sha.sha256(_cine_json.dumps(datos,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()).hexdigest()

def _cine_norma(v):
    a=_CineArray('b',v)
    n=_cine_math.sqrt(sum(q*q for q in a))
    if len(a)!=384 or n<=0:raise ValueError('La consulta no tiene un vector E5 válido.')
    return [q/n for q in a]

def _cine_cuaderno(datos,reloj):
    if (_cine_sello(datos)!='6b9a3967005613aa372ab4cf27024452289534aa00e8cd92a8c8bc5c8cac8e5c'
        or datos['edicion']!=_cine_sello(reloj) or len(reloj)!=332):
        raise ValueError('Las voces de la película no corresponden a este cuaderno de preguntas.')
    puntos={}
    for i,titulo,q,bruto in datos['preguntas']:
        p=puntos.setdefault(i,dict(titulo=titulo,preguntas=[],vectores=[]))
        p['preguntas'].append(q)
        p['vectores'].append(_cine_norma(_cine64.b64decode(bruto,validate=True)))
    return puntos

def _cine_entrada(ms):
    # Una marca que el reproductor y el índice breve asignan a la misma voz.
    t=(ms+999)//1000
    return f'{t//60:02d}:{t%60:02d}'

def _cine_buscar(reloj,observaciones,titulos,cuaderno,vector,q,similitudes,comparar_pares):
    """Recuperación por ejemplo y por pasaje, y contraste con el relato del plano."""
    consulta=_cine_norma(vector)
    preguntas={i:max(sum(a*b for a,b in zip(consulta,v))for v in punto['vectores'])for i,punto in cuaderno.items()}
    # El índice de pasajes incluye todas las voces, incluso sin pregunta adicional.
    candidatos=list(dict.fromkeys(sorted(similitudes,key=lambda i:(-round(similitudes[i],6),i))[:10]+
                                   sorted(preguntas,key=lambda i:(-round(preguntas[i],6),i))[:9]))
    textos=[]
    for i in candidatos:
        ms,k,j,voz=reloj[i]
        titulo=cuaderno[i]['titulo']if i in cuaderno else titulos[k]
        anotacion=observaciones.get((k,j),'')
        textos.append(titulo+'. '+(anotacion+' 'if anotacion else '')+voz)
    logits=list(comparar_pares(q,textos))
    if len(logits)!=len(candidatos)or not all(_cine_math.isfinite(x)for x in logits):raise ValueError('Comparación incompleta.')
    # La salida no contiene decisiones clínicas. Los umbrales solo ordenan sugerencias.
    filas=[]
    for indice,comparacion in zip(candidatos,logits):
        ms,k,j,voz=reloj[indice]
        p=preguntas.get(indice,0.)
        s=similitudes[indice]
        titulo=cuaderno[indice]['titulo']if indice in cuaderno else titulos[k]
        fila=dict(id=k,j=j,ms=ms,etiqueta=titulo,marca=_cine_entrada(ms),coseno=s,
                  ejemplo=p,comparacion=comparacion,indice=indice)
        filas.append(fila)
    return sorted(filas,key=lambda x:(-x['comparacion'],-x['coseno'],x['ms']))

def _cine_visibles(filas,n):
    """Solo sugerencias con una frase de esta edición. Una por comando de Unreal."""
    fuentes=set()
    for x in filas:
        if len(fuentes)>=n:return
        if x['id'] in fuentes:continue
        # Evitar proponer el fragmento menos distante cuando todo el material queda lejos.
        if x['comparacion']<-4.0 or max(x['ejemplo'],x['coseno'])<.84:continue
        if x['comparacion']< -1.0 and max(x['ejemplo'],x['coseno'])<.855:continue
        fuentes.add(x['id'])
        yield x

def _cine_contextual(fila):
    # Solo intercalar un destino adicional en una consulta libre del mismo recorrido.
    return (fila['id']=='trayecto' and fila['comparacion']>=-3.25 and
            max(fila['ejemplo'],fila['coseno'])>=.855 and min(fila['ejemplo'],fila['coseno'])>=.80)

def _cine_hilo(reloj,k,j):
    """Los enlaces conservan la pieza en varios planos. No saltan a otro caso publicado."""
    if k!='trayecto':return []
    claves=[(1,'La Y'),(5,'Pared'),(7,'Origen'),(8,'Función previa'),(13,'Punta libre'),
            (15,'Ruta'),(16,'Placa'),(18,'Sutura'),(19,'Por dentro'),(22,'Salida'),(23,'Recorrido')]
    indices={(clase,frase):ms for ms,clase,frase,_ in reloj}
    if j<4:pasos=[1,7,13,15,19]
    elif j<8:pasos=[1,5,7,8,13]
    elif j<14:pasos=[7,13,15,16,18]
    elif j<19:pasos=[7,15,16,18,19]
    else:pasos=[1,7,19,22,23]
    return [dict(marca=_cine_entrada(indices[k,num-1]),titulo=nombre,frase=num,
                 abrir='bypass trayecto '+str(num)) for num,nombre in claves if num in pasos and num!=j+1]


def _indice_injerto(texto):
    return texto.strip().casefold() in ('índice','indice')

def _puente_seis(reloj,n=6):
    # La lista de F4 necesita un comando diferente por fila.
    # Las seis anclas seleccionan voces publicadas, con índice desde uno en esta tabla.
    lecciones=[
        ('territorio',3,'El obstáculo dentro de la coronaria'),
        ('trayecto',1,'¿De dónde salió el vaso de la izquierda?'),
        ('conducto',1,'El extremo que sigue unido al cuerpo'),
        ('encuentro',5,'El hilo en el borde de la unión'),
        ('union',5,'Cómo se comunican por dentro'),
        ('dos_vias',7,'Lo que aporta cada camino')]
    voces={(k,j):ms for ms,k,j,voz in reloj}
    return [(k,i-1,_cine_entrada(voces[k,i-1]),titulo)for k,i,titulo in lecciones[:n]]

def _guia_minutos():
    return 'Seguí la misma arteria   ·   11:47 origen   /   12:55 punta libre   /   14:21 recorrido   /   17:13 por dentro'


def _mapa_pelicula(g):
    voces={(k,j):voz for k,j,voz,*_ in g['frases']}
    reloj=[(ms,k,j,voces[k,j])for ms,k,j,c in g['edicion']['entradas']]
    puntos=_cine_cuaderno(g['_cuaderno'],reloj)
    exigir(len(puntos)==43 and sum(len(v['preguntas'])for v in puntos.values())==82,'Faltan preguntas del recorrido.')
    exigir(all(0<=ix<len(reloj) and v['titulo'] and len(v['preguntas'])==len(v['vectores'])
               and all(q.strip()for q in v['preguntas'])for ix,v in puntos.items()),'Falta un enlace de lectura.')
    for ms,k,j,voz in reloj:
        exigir(tiempo(g,_cine_entrada(ms))==(k,j),'Una entrada corta apunta a otra voz.')
    return reloj,puntos

def _indice_cine(g,dentro=None):
    reloj,puntos=_mapa_pelicula(g)
    vistas=[]
    for i,v in sorted(puntos.items()):
        ms,k,j,voz=reloj[i]
        if dentro and k!=dentro:continue
        vistas.append(dict(minuto=_cine_entrada(ms),titulo=v['titulo'],preguntas=v['preguntas'],
                            comando=edicion(g,k,j)['abrir'],escena=k,frase=j+1,voz=voz))
    return vistas

def _comparar_cine(raiz,q,textos):
    p=raiz.expanduser().resolve().parent/'cruce'
    fichas={'tokenizer.json':'62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626',
            'pesos.onnx':'6c2513767fb63d008a4377bef7a7a3555433d9436342bb53e35a3a72ffc52d4b'}
    for nombre,sha in fichas.items():
        exigir((p/nombre).is_file(),'Falta el comparador local de cruce. Usá --recorrido o --tiempo sin modelos.')
        comprobar_archivo(p/nombre,sha)
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    ort.disable_telemetry_events()
    tok=Tokenizer.from_file(str(p/'tokenizer.json'))
    tok.enable_truncation(max_length=144)
    tok.enable_padding(pad_id=tok.token_to_id('<pad>'),pad_token='<pad>')
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=1
    opt.inter_op_num_threads=1
    opt.enable_cpu_mem_arena=False
    opt.enable_mem_pattern=False
    opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    for k in ('intra_op','inter_op'):opt.add_session_config_entry('session.'+k+'.allow_spinning','0')
    opt.add_session_config_entry('session.disable_prepacking','1')
    s=ort.InferenceSession(str(p/'pesos.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
    exigir(s.get_providers()==['CPUExecutionProvider'],'Se requiere el motor local de CPU.')
    nombres={'input_ids':'ids','attention_mask':'attention_mask','token_type_ids':'type_ids'}
    for i in range(0,len(textos),2):
        lotes=tok.encode_batch([(q,t) for t in textos[i:i+2]])
        entradas={campo.name:np.asarray([getattr(v,nombres[campo.name])for v in lotes],dtype=np.int64)for campo in s.get_inputs()}
        logits=s.run(['logits'],entradas)[0]
        exigir(logits.shape==(len(lotes),1)and np.isfinite(logits).all(),'No se pudo contrastar el pasaje.')
        yield from (float(z) for z in logits[:,0])

def _consulta_cine(datos,q,modelo,n):
    a,g,_,mod,b,filas=datos
    q=q.strip()
    exigir(0<len(q)<=4000 and '\0' not in q,'Escribí una pregunta sobre el video o usá --recorrido.')
    reloj,puntos=_mapa_pelicula(g)
    if _indice_injerto(q):
        vistas=[]
        for k,j,minuto,titulo in _puente_seis(reloj,n):
            r=vincular(datos,nodo(g,k,j,True),k,j)
            vistas.append(dict(minuto=minuto,tema=titulo,recorrido=_cine_hilo(reloj,k,j),**r))
        return dict(edicion=g['edicion']['titulo'],aviso=_guia_minutos(),resultados=vistas)
    v=codificar(q,modelo,mod)
    vo=_cine_norma(v)
    ubicacion={(k,j):i for i,(ms,k,j,voz)in enumerate(reloj)}
    sim={}
    for i,(amb,k,j,campo)in enumerate(filas):
        if amb!='operacion' or (k,j)not in ubicacion:continue
        ix=ubicacion[k,j]
        sim[ix]=max(sim.get(ix,-1.),sum(x*y for x,y in zip(vo,_cine_norma(vector(b,i)))))
    exigir(len(sim)==len(reloj),'Falta un vector de las voces.')
    obs={(k,j):f['observacion']for k,j,f,*_ in g['clases'] if k=='trayecto'}
    titulos={k:x['titulo']for k,x in g['escenas'].items()}
    orden=_cine_buscar(reloj,obs,titulos,puntos,v,q,sim,lambda q,textos:_comparar_cine(modelo,q,textos))
    resultados=[]
    for fila in _cine_visibles(orden,n):
        k,j=fila['id'],fila['j']
        r=vincular(datos,nodo(g,k,j,True),k,j)
        resultados.append(dict(minuto=fila['marca'],tema=fila['etiqueta'],recorrido=_cine_hilo(reloj,k,j),**r))
    aviso=('Sugerencias por significado. Revisá la voz y su fuente antes de usar el resultado.'if resultados else
        'Falta una coincidencia cercana. Nombrá el órgano o el vaso, o buscá el pasaje con --recorrido.')
    return dict(edicion=g['edicion']['titulo'],aviso=aviso,resultados=resultados)



# Archivo de autoría. Estas funciones se distribuyen dentro de scripts/consultar.py.
def verificar_aula(g):
    datos=g['aula']
    q=datos['preguntas']
    escena={(u,j) for u,j,*v in g['frases']}
    rutas={k+'/'+str(i)for k,i in escena}|{'inicio/0'}
    exigir(len(q)==252 and all((p['escena'],p['frase'])in escena and p['porque'] and p['pregunta'] for p in q),'Destino de aula incorrecto')
    exigir(len(datos['contextos'])==len(rutas) and {c['ruta'] for c in datos['contextos']}==rutas,'Faltan vistas')
    for c in datos['contextos']:
        exigir(len(c['items'])==len(c['tipos'])==len(set(c['items']))>=4 and all(0<=i<len(q) for i in c['items']),'Pregunta fuera de contexto')
    indice=g['_banco_aula']
    exigir(indice['revision']==datos['revision'] and indice['prefijo']=='query: ','Modelo de aula diferente')
    exigir([a[0]for a in indice['items']]==[x['pregunta']for x in q[:205]]and all(len(base64.b64decode(v,validate=True))==384 for _,v in indice['items']),'El banco perdió su correspondencia')
    for i,r in enumerate(_reloj_clase(g,'piel')):
        exigir(_tiempo_clase(g,'piel',r['minuto'])==('piel',i),'Minuto de piel incorrecto')
    extra=g['_observaciones']
    exigir(extra['revision']==datos['revision'] and extra['d']==384 and extra['prefijo']=='query: ','Formato de las observaciones incorrecto.')
    exigir(len(extra['datos'])==122 and all((k,j)in escena and p and len(base64.b64decode(raw,validate=True))==384 for k,j,p,raw in extra['datos']),'No se puede localizar alguna observación.')
    return dict(**_verificar_borde(g),**_verificar_pared(g),preguntas_de_observacion=122,marcas_de_piel=26,preguntas_de_aula=len(q),
                vistas_de_aula=len(rutas),vecinos_por_vista=sorted(set(len(c['items']) for c in datos['contextos'])))

def _verificar_borde(g):
    b=g['_borde']
    xs=b['aristas']
    mapa=_opciones_f4(dict(g,aula=g['_aula_borde'],frases=g['frases'][:-22]))
    previos={c['ruta']:c for c in g['_aula_anterior']['contextos']}
    exigir(len(xs)==len({(i,k,j)for i,_,k,j,_ in xs})==125 and
           len(previos)==588 and len(b['aula']['contextos'])==50,'Faltan enlaces de borde.')
    for c in b['aula']['contextos']:
        if c['ruta'] not in previos:
            exigir(c['ruta'].startswith('borde/') and len(c['items'])==16 and
                   c['tipos'][:4]==['guia']*4,'Guía de borde incompleta.')
            continue
        anterior=previos[c['ruta']]
        exigir(c['tipos'][1]=='enlace' and 205<=c['items'][1]<230 and
               all(c[k][:1]+c[k][2:]==anterior[k] for k in ('tipos','items')),
               'Se alteró una guía previa.')
    planos=b['leccion']['planos']
    for i,r in enumerate(_reloj_clase(g,'borde')):
        p=planos[i]
        q=b['aula']['preguntas'][i]
        exigir(p['id']==f'borde.{i+1:02d}' and p['url'].startswith('https://') and p['fuente'] and
               (q['escena'],q['frase'],q['nombre'],q['porque'])==('borde',i,p['titulo'],p['lectura']) and
               b['pasajes'][5*i][3]==q['pregunta']+' '+p['lectura'] and
               b['pasajes'][5*i+1][3]==p['titulo']+'. '+p['voz'],'Ficha o voz sin correspondencia.')
        exigir(_tiempo_clase(g,'borde',r['minuto'])==('borde',i) and
               edicion(g,'borde',i) is None,'El reloj local no corresponde a la frase.')
        enlaces=[(t,k,j,s) for n,t,k,j,s in xs if n==i]
        esperados=[('observacion','borde',j,planos[j]['lectura']) for k,j in mapa['borde',i] if k in ('borde','pared') and j!=i]
        esperados.append(('referencia',p['destino'],p['local'],p['lectura']))
        exigir(enlaces==esperados and len(esperados)==5,'Las cuatro filas de F4 y la referencia deben coincidir con el grafo.')
    return dict(marcas_de_borde=25,vectores_de_borde=125,aristas_de_borde=125,entradas_a_borde=25,
                vectores_de_base=3706,fichas=len(g['clases']),revision_de_aula=g['aula']['banco'])

def sugerencias(g,k,j,limite):
    j=0 if j is None else j
    exigir(j>=0,'La primera frase se indica con 1.')
    pos=k+'/'+str(j)
    contexto=next((v for v in g['aula']['contextos'] if v['ruta']==pos),None)
    exigir(contexto is not None,'Esa combinación de escena y frase no está en el índice.')
    respuesta=[]
    for i,modo in zip(contexto['items'][:limite],contexto['tipos'][:limite]):
        p=g['aula']['preguntas'][i]
        destino=p['escena'];frase=p['frase']
        paso=nodo(g,destino,frase,True)
        respuesta.append(dict(pregunta=p['pregunta'],relacion=modo,que_observar=p['porque'],
            preguntas_sobre_lo_visible=([p['pregunta']] if destino in ('borde','pared') else
                [texto for a,b,texto,_ in g['_observaciones']['datos']if (a,b)==(destino,frase)]),
            comando=paso['comando'],numero=frase+1,origen=ancla(k,j),medio=_medio(g,destino,frase),
            voz=paso['voz'],limite=paso.get('limite',g['escenas'][destino]['limite']),
            fuentes=paso.get('ficha',{}).get('fuentes') or paso.get('fuentes',[])))
    return respuesta



def _reloj_clase(g,escena):
    """Marcas de una clase autónoma. No se suma su reloj a la edición integrada."""
    def marca(ms):
        return f'{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
    voces={n:v for k,n,v,*resto in g['frases'] if k==escena}
    filas=[]
    for k,n,f in g['clases']:
        if k!=escena:continue
        i=round(1000*f['inicio']);fin=round(1000*f['fin'])
        exigir(i<fin and (filas[-1]['hasta']==marca(i) if filas else i==0) and n==len(filas),'Revisá el orden de la lección de '+escena+'.')
        r=dict(edicion='Clase independiente de la película integrada',minuto=marca(i),hasta=marca(fin),
               titulo=f['nombre'],preguntas=[f['duda']],comando=ancla(k,n),escena=k,frase=n+1,voz=voces[n])
        if k=='piel':r['video']='Piel y hemostasia · Por qué sangra al abrir el pecho.mp4'
        else:
            libro=g['_'+k]['leccion']
            if k=='pared':
                r['video']='Bypass coronario · Las arterias de la pared torácica.mp4'
                if 'figura' in f:r['figura']=f['figura']
            r.update(clase=libro['titulo'],version=libro['version'],tema=f['tema'],observacion=f['observacion'],
                     fuentes=f['fuentes'],metodo=f['metodo'],limite=f['limite'])
        filas.append(r)
    exigir(len(filas)=={'piel':26,'borde':25,'pared':22}[escena],'Faltan marcas de la clase independiente.')
    return filas

def _medio(g,k,j):
    if k in ('piel','borde','pared'):
        r=_reloj_clase(g,k)[j or 0]
        if k in ('borde','pared'):
            return dict(clase=r['clase'],version=r['version'],edicion=r['edicion'],desde=r['minuto'],hasta=r['hasta'],
                        **({'archivo':r['video']}if k=='pared'else {}))
        return dict(clase=r['edicion'],archivo=r['video'],desde=r['minuto'],hasta=r['hasta'])
    r=edicion(g,k,j)
    if r:return dict(clase='Edición integrada',desde=r['desde'],capitulo=r['nombre'])
    return dict(clase='En la app. Sin marca directa en la película integrada.')

def _tiempo_clase(g,escena,momento):
    p=re.fullmatch(r'(?:00:)?([0-9]{1,2}):([0-5][0-9])(?:[.,]([0-9]{1,3}))?',momento)
    exigir(p,'Usá M:SS o MM:SS.mmm de la clase de '+escena+'.')
    marca=f"{int(p[1]):02d}:{p[2]}."+(p[3]or'').ljust(3,'0')
    filas=_reloj_clase(g,escena)
    for r in filas:
        if r['minuto']<=marca<r['hasta']:return escena,r['frase']-1
    raise ValueError(f"La clase independiente de {escena} dura {filas[-1]['hasta']}. Para la película completa omití --dentro {escena}.")


def _nota_a_punto(g,d):
    """Vista de lectura limitada a los campos públicos de un punto de estudio.
    Nunca ejecuta la pregunta ni la imprime. No añade las dudas al grafo.
    """
    exigir(isinstance(d,dict) and type(d.get('formato')) in (int,float) and d['formato']==1,'La nota no usa el formato de Operación.')
    def num(k,a,b):
        v=d.get(k)
        exigir(type(v) in (int,float) and a<=v<=b and math.isfinite(v),'Campo numérico inválido en la nota.')
        return v
    def llave(k):
        exigir(type(d.get(k))==bool,'Falta un estado lógico de la anotación.')
        return d[k]
    def cadena(k,limite):
        exigir(type(d.get(k))==str and 0<len(d[k])<=limite,'Campo de la anotación incompleto.')
        return d[k]
    k=cadena('escena',80)
    huella=cadena('indice',64)
    exigir(re.fullmatch('[a-fA-F0-9]{64}',huella),'Identificador de la revisión incorrecto.')
    f=num('frase',0,9999)
    exigir(f==int(f),'Ordinal incorrecto.')
    j=int(f);pide=cadena('falta',32)
    planes={
       'Conexión':['Encontrar el origen y el destino por separado.','Seguir el mismo elemento y su apoyo en los dos sentidos.','Agregar el vínculo y su motivo solo si falta.'],
       'Explicación':['Identificar qué entra, qué cambia y qué se observa.','Detener la imagen antes de la acción y predecir qué pasaría al cambiar una variable.','Repetir en el mismo instante y comprobar la diferencia visible.'],
       'Evidencia':['Escribir la afirmación que se quiere comprobar.','Abrir la fuente y comprobar qué tejido, población o medición corresponde.','Distinguir modelo, dato y suposición. Indicar qué falta si la fuente no alcanza.']}
    exigir(pide in planes and (k in g['escenas'] or k=='inicio'and j==0),'Esta nota no pertenece a una escena conocida.')
    ensayo=llave('ensayo');control=llave('control')
    exigir(not ensayo or k=='piel','El ensayo registrado no corresponde a esta vista.')
    if k!='inicio':exigir(any(v[:2]==[k,j]for v in g['frases']),'La posición ya no existe en el paquete.')
    if k!='pared' and huella==g['_aula_borde']['banco']:g=dict(g,aula=g['_aula_borde'])
    elif k not in ('borde','pared') and huella==g['_aula_anterior']['banco']:g=dict(g,aula=g['_aula_anterior'])
    ult=huella==g['aula']['banco']
    # Si cambió el banco no se atribuye a una frase de otra edición la voz anterior.
    r=dict(escena=k,frase_en_app=j+1,falta=pide,estado='resuelta'if llave('resuelta')else'pendiente',
        banco='coincide' if ult else 'otra revisión',comprobacion=planes[pide])
    if not ult:
        r['aviso']='El índice cambió. Verificá el origen en la aplicación antes de vincularlo a una frase de esta edición.'
        return r
    if k!='inicio':r.update(origen=ancla(k,j),medio=_medio(g,k,j))
    else:r['origen']='Inicio de Operación'
    if ensayo:
        r['comparar']=dict(condicion='B'if control else'A',profundidad=num('profundidad',0,1),
              tiempo_relativo=num('tiempo_relativo',0,1),accion='Mantené la profundidad y el reloj. Pulsá D para cambiar una sola condición.')
        j=19 if control else 17
        r['medio']['alcance']='Reloj de la clase anterior al ensayo. El laboratorio tiene un reloj aparte.'
    r['contexto_del_banco']=dict(escena=k,frase=j+1)
    r['sugerencias']=sugerencias(g,k,j,4)
    r['aviso']='Estas rutas corresponden a la vista. Leé la pregunta en Mis dudas y comprobá en la app si alguna la resuelve. Esta lectura excluye texto privado y no cambia el estado.'
    return r

def _revisar_nota(g,p):
    import stat
    exigir(p.suffix.lower()=='.json'and p.is_file() and not p.is_symlink() and stat.S_ISREG(p.stat().st_mode),'Seleccioná un solo archivo JSON de Mis dudas.')
    with p.open('rb')as entrada:
        datos=entrada.read(12289)
    exigir(len(datos)<=12288,'El archivo supera el tamaño de una anotación.')
    try:d=json.loads(datos.decode('utf-8-sig'))
    except (ValueError,RecursionError):raise ValueError('Nota ilegible.')from None
    return _nota_a_punto(g,d)


# El índice de preguntas y sus destinos se entrega en references/grafo.json.
# Solo lectura. Limitamos las aristas a lo que se ofrece con el campo vacío.
def _punto_guiado(g,texto):
    m=re.fullmatch(r'([a-z0-9_]{1,64})/([1-9][0-9]{0,2})',texto)
    if m:par=(m[1],int(m[2])-1)
    elif texto.startswith(('piel@','borde@','pared@')):par=_tiempo_clase(g,*texto.split('@',1))
    else:
        exigir(':'in texto,'Usá escena/frase, MM:SS de la operación, piel@MM:SS, borde@MM:SS o pared@MM:SS.')
        par=tiempo(g,texto)
    k,j=par
    exigir((k=='inicio' and j==0)or any(a==k and b==j for a,b,*_ in g['frases']),'La escena o su frase no figuran en esta edición.')
    return k,j

def _opciones_f4(g):
    # Cada fila coincide con Ver en 3D. El número del botón se cuenta desde arriba.
    banco=g['aula']['preguntas']
    mapa={}
    for contexto in g['aula']['contextos']:
        k,j=contexto['ruta'].split('/')
        nodos=[]
        for ix in contexto['items'][:4]:
            fila=banco[ix]
            nodos.append((fila['escena'],fila['frase']))
        mapa[k,int(j)]=tuple(nodos)
    exigir(len(mapa)==len(g['frases'])+1 and all(len(v)==4 and len(set(v))==4 and all(f in mapa for f in v)for v in mapa.values()),'Las rutas de F4 no coinciden con esta edición.')
    return mapa

def _trayectorias(mapa,inicio):
    # El grafo de preguntas admite regresos. La visita por niveles evita ciclos.
    from collections import deque
    anterior={inicio:None}
    pendientes=deque([inicio])
    while pendientes:
        p=pendientes.popleft()
        for n,d in enumerate(mapa[p],1):
            if d in anterior:continue
            anterior[d]=(p,n)
            pendientes.append(d)
    return anterior

def _tramo_guiado(anterior,hasta):
    if hasta not in anterior:return None
    saltos=[]
    punto=hasta
    while anterior[punto]is not None:
        antes,n=anterior[punto]
        saltos.append((antes,n,punto))
        punto=antes
    return saltos[::-1]

def _llegar_por_pregunta(g,hasta):
    """Buscar una entrada real de F4 en esa misma escena, sin inventar una arista."""
    k,j=hasta
    if k=='inicio':
        return dict(modo='inicio',uso='Volvé a Inicio de Operación.')
    if k in ('borde','pared'):
        return dict(modo='comando_directo',pegar_en_f4=ancla(k,j),fila=1,
                    se_abre=k+'/'+str(j+1),voz_de_llegada=g['_'+k]['leccion']['planos'][j]['voz'],
                    uso='Escribí el comando en F4 y confirmá que la frase coincide.')
    opciones=[z for z in g['aula']['preguntas']if z['escena']==k and z['frase']<=j]
    exigir(bool(opciones),'No hay una entrada anterior en esa escena.')
    fila=max(opciones,key=lambda x:x['frase'])
    n=fila['frase']
    texto=next(t for escena,i,t,*_ in g['frases']if escena==k and i==j)
    return dict(modo='pregunta_y_relato',pegar_en_f4=fila['pregunta'],fila=1,
        se_abre=k+'/'+str(n+1),continuar_frases=j-n,hasta=k+'/'+str(j+1),voz_de_llegada=texto,
        uso='Pegá la pregunta completa en F4 con Ctrl+V. Confirmá el texto y elegí Ver en 3D en la primera fila. '+
             ('Dejá avanzar el relato hasta escuchar la frase indicada.'if j!=n else 'El destino coincide con el inicio de esa pregunta.'))

def _mapa_paginas(g):
    """Mismas listas de sugerencias que dibuja el F4 vacío en la edición 07."""
    banco=g['aula']['preguntas']
    primeras=_opciones_f4(g)
    mapa={}
    for c in g['aula']['contextos']:
        k,j=c['ruta'].split('/')
        q=[banco[i] for i in c['items']]
        nodos=tuple((p['escena'],p['frase']) for p in q)
        exigir(nodos[:4]==primeras[k,int(j)] and all(p in primeras for p in nodos),
               'Falta una pregunta en las páginas de F4.')
        mapa[k,int(j)]=nodos
    return mapa

def _pagina(fila,cantidad):
    pagina=(fila-1)//4
    total=(cantidad+3)//4
    if pagina<=total-pagina:
        n=pagina;sentido='derecha'
    else:
        n=total-pagina;sentido='izquierda'
    return dict(pagina=pagina+1,paginas=total,fila=(fila-1)%4+1,flecha=sentido if n else None,pulsaciones=n)

def _camino_paginas(mapa,inicio):
    """Cada paso requiere abrir F4, girar las páginas indicadas y pulsar Ver en 3D."""
    import heapq
    anterior={inicio:None}
    mejor={inicio:(0,0)}
    contador=0
    pendientes=[(0,0,contador,inicio)]
    while pendientes:
        coste,saltos,_,u=heapq.heappop(pendientes)
        if mejor[u]!=(coste,saltos):continue
        for fila,v in enumerate(mapa[u],1):
            cambios=_pagina(fila,len(mapa[u]))['pulsaciones']
            nuevo=(coste+2+cambios,saltos+1)
            if v in mejor and mejor[v]<=nuevo:continue
            mejor[v]=nuevo
            anterior[v]=(u,fila)
            contador+=1
            heapq.heappush(pendientes,(*nuevo,contador,v))
    return anterior


def camino(g,argumentos):
    exigir(2<=len(argumentos)<=8,'Indicá origen, destino y hasta seis puntos intermedios en orden.')
    mapa=_mapa_paginas(g)
    pasos=[_punto_guiado(g,t)for t in argumentos]
    def ruta(par):
        return par[0]+'/'+str(par[1]+1)
    def identificar(par):
        k,j=par
        if k=='inicio':return dict(punto=ruta(par),abrir='Inicio de Operación')
        if k in ('piel','borde','pared','trayecto','quirofano','ecoguia')or j==0:comando=ancla(k,j)
        else:
            t=next((m for m,u,i,*_ in g['edicion']['entradas']if (u,i)==par),None)
            comando=('bypass '+f'{t//60000:02d}:{t//1000%60:02d}.{t%1000:03d}')if t is not None else None
        return dict(punto=ruta(par),abrir=comando or ancla(k,j),frase_al_abrir=1 if not comando else j+1,
                    avanzar_hasta=j+1,medio=_medio(g,k,j))
    detalle=dict(estado='conectado',origen=identificar(pasos[0]),destino=identificar(pasos[-1]),
       acceso_por_texto=_llegar_por_pregunta(g,pasos[-1]),
       uso='Pausá en cada vista y abrí F4 con el campo vacío. Con el campo vacío, usá la flecha indicada para ir a la página. Contá las filas desde arriba y tocá Ver en 3D. Confirmá que coincide la pregunta.',
       alcance='Se minimiza la suma de aperturas de F4, cambios de página y pulsaciones de Ver en 3D. Es una ruta de estudio. Una conexión no prueba una relación de causa y efecto.',
       revision=g['aula']['banco'],pasos=[])
    for u,v in zip(pasos,pasos[1:]):
        recorrido=_tramo_guiado(_camino_paginas(mapa,u),v)
        if recorrido is None:
            detalle['estado']='sin_ruta_visible'
            detalle['interrupcion']=dict(desde=ruta(u),hasta=identificar(v),alternativa=_llegar_por_pregunta(g,v),
                observacion='No hay un camino a través de las páginas de sugerencias. El contenido sí existe. Comprobá si conviene ofrecer un enlace antes de volver a producirlo.',
                preguntas_en_origen=[p['pregunta']for p in sugerencias(g,u[0],u[1],4)])
            if u[0] in ('borde','pared'):
                detalle['interrupcion']['referencia_de_origen']=next(x for x in
                    nodo(g,*u,breve=True)['conexiones'] if x['tipo']=='referencia')
            break
        for partida,fila,destino in recorrido:
            datos=sugerencias(g,partida[0],partida[1],fila)[fila-1]
            exigir(datos['comando']==ancla(*destino)and datos['numero']==destino[1]+1,'Cambió la frase de destino.')
            detalle['pasos'].append(dict(desde=ruta(partida),**_pagina(fila,len(mapa[partida])),hasta=ruta(destino),**{c:datos[c]for c in
                ['pregunta','que_observar','voz','relacion','medio','fuentes','limite']}))
    detalle['saltos']=len(detalle['pasos'])
    detalle['pulsaciones']=sum(2+x['pulsaciones'] for x in detalle['pasos'])
    if detalle['estado']=='conectado'and not detalle['saltos']:detalle['estado']='ya_en_el_destino'
    return detalle



def main():
    q=argparse.ArgumentParser(description='Contexto portátil de Anatomy Astra. Consulta de solo lectura.')
    grupo=q.add_mutually_exclusive_group(required=True)
    grupo.add_argument('--verificar',action='store_true')
    grupo.add_argument('--listar',action='store_true')
    grupo.add_argument('--video',metavar='PREGUNTA',help='Sugerir un pasaje de la edición integrada con los modelos locales.')
    grupo.add_argument('--recorrido',action='store_true',help='Consultar las preguntas sin modelos. Elegí --dentro piel, --dentro borde o --dentro pared para los relojes independientes.')
    grupo.add_argument('--nodo')
    grupo.add_argument('--camino',nargs='+',metavar='PUNTO',help='Rutas F4 entre dos o más puntos. Ejemplo 09:10.144 borde/12 o borde@02:24 borde/21.')
    grupo.add_argument('--revisar-nota',metavar='ARCHIVO.json',type=Path,help='Recuperar un punto de Mis dudas sin repetir el texto de la nota. Lectura local.')
    grupo.add_argument('--sugerir',metavar='ESCENA',help='Preguntas, observación, escena de destino, voz y fuentes desde una frase del modelo.')
    grupo.add_argument('--tiempo',metavar='MM:SS',help='Marca de la película integrada. Admite milisegundos. Usá --dentro piel, --dentro borde o --dentro pared para sus clases independientes.')
    grupo.add_argument('--criterio',type=int)
    grupo.add_argument('--pregunta')
    grupo.add_argument('--parecidos',metavar='NODO',help='Buscar desde una voz con --frase. Sin frase, borde y pared usan el promedio de sus propias voces.')
    q.add_argument('--frase',type=int,help='Posición para el lector, desde 1.')
    q.add_argument('--ambito',choices=['operacion','criterio','todo'],default='operacion')
    q.add_argument('--dentro',help='Acotar una búsqueda a la escena seleccionada, por ejemplo trayecto.')
    q.add_argument('--limite',type=int,choices=range(1,11),default=None)
    q.add_argument('--modelo',type=Path,default=Path.home()/'Documents/Anatomy Astra/Coordinacion/busqueda')
    q.add_argument('--edicion',choices=['completa','pared','integrada'],help='Con --tiempo. Completa = 45:10, pared = 05:01, integrada = 41:52 (heredada).')
    args=q.parse_args()
    if args.edicion and (not args.tiempo or args.dentro or args.frase is not None):q.error('Indicá --edicion con --tiempo. Para un nodo usá --nodo y --frase.')
    if args.limite is None:args.limite=4 if args.sugerir else 3
    datos=cargar()
    a,g,_,mod,b,filas=datos
    j=None if args.frase is None else args.frase-1
    if j is not None:exigir(args.nodo or args.parecidos or args.sugerir,'--frase se usa con --nodo, --parecidos o --sugerir')
    if args.dentro:exigir(args.dentro in g['escenas'] and args.ambito!='criterio','Ámbito desconocido')
    if args.camino:
        exigir(not args.dentro and args.ambito=='operacion','El itinerario se define por los puntos indicados.')
        return camino(g,args.camino)
    if args.revisar_nota:return _revisar_nota(g,args.revisar_nota)
    if args.sugerir:return sugerencias(g,args.sugerir,j,args.limite)
    if args.verificar:return verificar(datos)
    if args.recorrido:return _reloj_clase(g,args.dentro) if args.dentro in ('piel','borde','pared') else _indice_cine(g,args.dentro)
    video=re.fullmatch(r'v[ií]deo\s*:\s*(.*)',(args.pregunta or '').strip(),re.I|re.S)
    if args.video is not None or video:
        exigir(not args.dentro and args.ambito=='operacion','El video ya delimita la búsqueda. Para una escena usá --recorrido --dentro.')
        return _consulta_cine(datos,args.video if args.video is not None else video[1],args.modelo,args.limite)
    if args.listar:return [(k,z['titulo'])for k,z in g['escenas'].items()]
    if args.criterio is not None:return criterio(a,args.criterio)
    if args.tiempo is not None:
        avisos={}
        if not args.edicion and not args.dentro:
            sys.path.insert(0,str(Path(__file__).resolve().parent))
            import recorrido
            material=recorrido.leer()
            instante=recorrido.a_ms(args.tiempo)
            opciones=[]
            for etiqueta in ('completa','pared'):
                if instante>=recorrido.ms(material[etiqueta]['cuadros']):continue
                x=recorrido.resolver(material,etiqueta,instante)
                cmd=x.get('vista',{}).get('f4',x.get('comando_de_la_frase'))
                opciones.append(dict(video=x['archivo'],comando=cmd,frase=x['texto'],usar='--edicion '+etiqueta+' --tiempo '+args.tiempo))
            if instante<g['edicion']['duracion_ms']:
                clave,n=tiempo(g,args.tiempo)
                opciones.append(dict(video=g['edicion']['titulo'],comando=ancla(clave,n),frase=nodo(g,clave,n,True)['voz'],usar='--edicion integrada --tiempo '+args.tiempo))
                avisos=dict(antes_de_interpretar='El minuto existe en varios montajes. Identificá el título y elegí una opción. El detalle heredado que sigue se refiere solo a la película de 41:52.',opciones_por_edicion=opciones)
            elif opciones:args.edicion='completa'
            else:raise ValueError('Este tiempo queda fuera de las tres ediciones.')
        if args.edicion in ('completa','pared'):
            sys.path.insert(0,str(Path(__file__).resolve().parent))
            import recorrido
            res=recorrido.resolver(recorrido.leer(),args.edicion,recorrido.a_ms(args.tiempo))
            if 'vista' in res:k,j='pared',res['vista']['n']-1
            elif 'comando_de_la_frase'in res:k,j=res['comando_de_la_frase'].split()[1],int(res['frase_en_clase'])-1
            else:return {'lectura_del_montaje':res}
            return dict(lectura_del_montaje=res,**vincular(datos,nodo(g,k,j),k,j))
        k,j=_tiempo_clase(g,args.dentro,args.tiempo) if args.dentro in ('piel','borde','pared') else tiempo(g,args.tiempo)
        exigir(not args.dentro or args.dentro==k,'Esa marca no corresponde a la escena elegida.')
        return {**avisos,**vincular(datos,nodo(g,k,j),k,j)}
    if args.nodo:return vincular(datos,nodo(g,args.nodo,j),args.nodo,j)
    excluir=None
    if args.parecidos:
        k=args.parecidos
        if k in ('borde','pared') and j is None:
            voces=[_cine_norma(vector(b,i))for i,(amb,x,_,c)in enumerate(filas) if x==k and c.startswith('voz.')]
            exigir(len(voces)==(25 if k=='borde'else 22),'Faltan voces para representar esta clase.')
            promedio=[sum(col)/len(voces)for col in zip(*voces)]
            resultados=buscar(datos,promedio,args.ambito,args.limite,args.dentro,excluir=('operacion',k,None))
            for registro in resultados:registro['comparado_con']=f'Promedio de las {len(voces)} voces normalizadas de {k}'
            return resultados
        exigir(j is not None,'Indicá también --frase')
        nodo(g,k,j,True)
        i=next(ix for ix,f in enumerate(filas)if f[:3]==('operacion',k,j)and f[3].startswith('voz.'))
        origen=vector(b,i);excluir=('operacion',k,j)
    else:origen=codificar(args.pregunta,args.modelo,mod)
    return buscar(datos,origen,args.ambito,args.limite,args.dentro,excluir)

if __name__=='__main__':
    try:print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (OSError,ValueError,KeyError,TypeError,IndexError,zlib.error,StopIteration)as e:
        print('Revisá la consulta o el paquete.',str(e),file=sys.stderr);sys.exit(2)


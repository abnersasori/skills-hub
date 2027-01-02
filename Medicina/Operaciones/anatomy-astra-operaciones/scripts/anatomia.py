"""Datos geométricos de la lección de Anatomy Astra. Ejes propios de esta edición y distancias en cm.
Lee la muestra portátil o revisa los GLB en su fuente. Python 3.10+. Sin Internet ni dependencias.
"""
from pathlib import Path
import functools, math, struct, hashlib, re, json, argparse, sys, bisect
BASE=Path(__file__).resolve().parent.parent
ATLAS={'arteria':[884,893,1081,1257,1258,1260,1291,1293,1321,1329],
       'hueso':[481,506,556,565,617,661,689],'viscera':[1945,1952,1953]}
def leer(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def exigir(cond,detalle):
    if not cond:raise ValueError(detalle)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norma(a):return math.sqrt(dot(a,a))
def unit(a):
    m=norma(a)
    exigir(m>1e-13,'Dirección indefinida.')
    return mul(a,1/m)
def perp(p,t):return unit(sub(p,mul(t,dot(p,t))))
def k(u):return min(1.,max(0.,u))
def suave(a,b,x):
    t=k((x-a)/(b-a))
    return t*t*(3.-2.*t)
def mix(a,b,t):return add(a,mul(sub(b,a),t))
def red(v):return [round(x,6) for x in v]
def piezas(raiz):
    """Únicamente para el formato de Fuente en la solución. Cada malla conserva su id local."""
    src=raiz/'Fuente'
    nombres={int(x[1]):x for x in leer(src/'piezas.json')}
    d={}
    for familia,ids in ATLAS.items():
        b=(src/(familia+'.glb')).read_bytes()
        sig,ver,total,long0,typ=struct.unpack_from('<4sIII4s',b)
        exigir((sig,ver,total,typ)==(b'glTF',2,len(b),b'JSON'),'GLB distinto en '+familia)
        g=json.loads(b[20:20+long0])
        pr=g['meshes'][0]['primitives'][0]
        exigir(pr.get('mode',4)==4 and b[24+long0:28+long0]==b'BIN\0','Se requieren triángulos GLB.')
        def acceso(n,tipo):
            a=g['accessors'][pr['indices']if n=='indices'else pr['attributes'][n]]
            v=g['bufferViews'][a['bufferView']]
            st=struct.Struct('<'+{'VEC2':'2','VEC3':'3','SCALAR':'1'}[tipo]+{5126:'f',5125:'I',5123:'H'}[a['componentType']])
            exigir(a['type']==tipo and 'sparse' not in a and v.get('buffer',0)==0 and v.get('byteStride',st.size)==st.size,'Atributo GLB incompatible.')
            inicio=28+long0+v.get('byteOffset',0)+a.get('byteOffset',0)
            exigir(inicio+st.size*a['count']<=len(b),'Atributo truncado.')
            return st,inicio,a['count']
        uv,j,n=acceso('TEXCOORD_0','VEC2')
        pos,i,nt=acceso('POSITION','VEC3')
        indice,h,nv=acceso('indices','SCALAR')
        exigir(nt==n and nv%3==0 and indice.format in ('<1I','<1H'),'Índices incompatibles.')
        idx={}
        for numero in ids:
            exigir(nombres[numero][0]==familia,'Familia equivocada para '+str(numero))
            d[str(numero)]={'nombre':nombres[numero][2],'vert':[],'tri':[]}
        for num,(id_,_) in enumerate(uv.iter_unpack(memoryview(b)[j:j+n*uv.size])):
            if id_ not in ids:continue
            z=str(int(id_))
            x,alto,y=pos.unpack_from(b,i+num*pos.size)
            idx[num]=z,len(d[z]['vert'])
            d[z]['vert'].append(red((100*x,100*y,100*alto)))
        tri=struct.Struct('<3'+indice.format[-1])
        for a,b2,c in tri.iter_unpack(memoryview(b)[h:h+nv*indice.size]):
            if a not in idx:
                exigir(b2 not in idx and c not in idx,'Triángulo entre piezas.')
                continue
            z,ia=idx[a]
            exigir(idx[b2][0]==z==idx[c][0],'Triángulo entre piezas.')
            d[z]['tri'].append([ia,idx[c][1],idx[b2][1]])
    return d

def segmento(p,a,b):
    ab=sub(b,a)
    return math.dist(p,mix(a,b,k(dot(sub(p,a),ab)/max(1e-22,dot(ab,ab)))))
def distancia_tri(p,a,b,c):
    # Distancia al plano si la proyección cae dentro. En otro caso, al borde más cercano.
    v=cross(sub(b,a),sub(c,a))
    if dot(v,v)>1e-18 and all(dot(cross(sub(y,x),sub(p,x)),v)>=-1e-17 for x,y in ((a,b),(b,c),(c,a))):
        return abs(dot(sub(p,a),unit(v)))
    return min(segmento(p,a,b),segmento(p,b,c),segmento(p,c,a))
def distancia(p,obj):
    v=obj['vert']
    return min(distancia_tri(p,v[a],v[b],v[c])for a,b,c in obj['tri'])
def muestra(curva,s,pulso=0.):
    # Cada fila es [arco, centro, desplazamiento de pulso, radio]. Mismo Hermite que AstraInjerto.inl.
    i=max(0,min(len(curva)-2,bisect.bisect_right([r[0]for r in curva],s)-1))
    a,b=curva[i:i+2]
    z,c=curva[max(i-1,0)],curva[min(i+2,len(curva)-1)]
    ds=b[0]-a[0]
    t=k((s-a[0])/ds)
    va=mul(sub(b[1],z[1]),ds/(b[0]-z[0]))
    vb=mul(sub(c[1],a[1]),ds/(c[0]-a[0]))
    p=add(mix(a[1],b[1],t*t*(3.-2*t)),mul(sub(mul(va,1-t),mul(vb,t)),t*(1-t)))
    return add(p,mul(mix(a[2],b[2],t),pulso)),a[3]+t*(b[3]-a[3])
def ruta(puntos):
    out=[]
    s=0.
    for p,r in puntos:
        if out:s+=math.dist(out[-1][1],p)
        out.append([s,p,(0.,0.,0.),r])
    return out
def encuentro(d,pulso,libre):
    """Dos extremos en un instante del modelo. 'libre' es una apertura de exposición, no una fase de disección."""
    s=d['union_da']
    exigir(0<=pulso<=1 and 0<=libre<=1 and 6.87<=s<=11.24,'Parámetros fuera del dominio de esta lección.')
    c,r=muestra(d['da'],s,pulso)
    t=unit(sub(muestra(d['da'],s+.035,pulso)[0],muestra(d['da'],s-.035,pulso)[0]))
    a=perp((-.46,.89,0.),t)
    llegada=unit(sub(mul(t,.763),mul(a,.647)))
    centro=add(c,mul(a,r))
    u=unit((.057,.071,-.996))
    n=perp((.2545,.9635,.0832),u)
    ancho=cross(n,u)
    delta=add(sub(mul(ancho,.352),mul(u,.272)),mul(n,.667))
    direccion=unit(add(sub(mul(u,.849),mul(ancho,.41)),mul(n,.34)))
    der=mul(unit((-.294,.698,-1.)),.11)
    alta=ruta([(p[:3],p[3])for p in d['alta']]+[(sub(d['salida_alta'],der),.147),(d['salida_alta'],.147)])
    baja=[(d['salida_alta'],.147),(add(d['salida_alta'],der),.147)]
    for p,dp,radio in d['baja']:baja.append((add(p,mul(dp,pulso)),radio))
    for dist,radio in [(1.073,.124),(.654,.114),(.368,.111),(.158,.111),(0.,r*.8)]:
        paso=sub(delta,mul(sub(direccion,llegada),min(dist,.383)))
        baja.append((add(sub(centro,mul(llegada,dist)),mul(paso,libre*suave(1.42,.26,dist))),radio))
    return alta,ruta(baja),centro
def recorrer(curvas,u):
    a,b,_=curvas
    s=u*(a[-1][0]+b[-1][0])
    return muestra(a,s) if s<=a[-1][0] else muestra(b,s-a[-1][0])
def proyectar(p,cam):
    # Convención de MarcoPiel::Insertar. Coordenadas desde el centro en unidades de altura de panel.
    q=sub(p,cam['centro'])
    g,t=map(math.radians,(cam['giro'],-cam['eleva']))
    frente=(math.cos(g)*math.cos(t),math.sin(g)*math.cos(t),math.sin(t))
    der=(-math.sin(g),math.cos(g),0.)
    arr=cross(frente,der)
    f=cam['alto']*max(.55,1.+.27*dot(q,frente)/cam['alto'])
    return dot(q,der)/f,-dot(q,arr)/f
def abrir(p,lado,u):
    # Pared, solo antes de movilizar. Las coordenadas de la raíz no cambian.
    x,y,z=p
    def dx(z):
        return (6.5 if lado>0 else 4.1)*(.51+.49*suave(38.3,42.2,z)*(1.-suave(49.,54.3,z)))*suave(36.2,38.48,z)*(1-suave(54.05,55.4,z))
    a=dx(54.05)*(1-suave(54.05,57.04 if lado>0 else 56.54,z))if z>54.05 else dx(z)
    return (x+lado*u*(1-suave(2.8,15.7,abs(x)))*a,y,z)


def en_pared(d,lado,z,u=0.):
    eje=d['pared']['893' if lado>0 else '884']
    xs=eje['original']
    exigir(xs[-1][2]<=z<=xs[0][2],'Altura fuera del atlas.')
    t=(xs[0][2]-z)*(2 if lado>0 else 4)
    i=min(int(t),len(xs)-2);f=t-i
    def hermite(col):
        p,a,b,q=[xs[max(0,min(len(xs)-1,i+n))][col]for n in (-1,0,1,2)]
        delta=b-a
        m=0 if (a-p)*delta<=0 else 2.*delta*(a-p)/(b-p)
        n=0 if (q-b)*delta<=0 else 2.*delta*(q-b)/(q-a)
        return a+f*(m+f*(3*delta-2*m-n+f*(m+n-2*delta)))
    p=(hermite(0),hermite(1),z)
    if 39.2<z<54.22:
        t=(z-36.5)*12
        i=int(t)
        c=mix(eje['lecho'][i],eje['lecho'][i+1],t-i)
        p=mix(p,(c[0],c[1],z),suave(39.2,39.32,z)*(1.-suave(53.75,54.22,z)))
    return abrir(p,lado,u)

@functools.lru_cache(maxsize=3)
def correspondencia(vertices,caras,estaciones):
    # Las mallas son las del caso docente 07. Los límites siguientes son tolerancias de regresión.
    cuerpo={'vert':vertices,'tri':caras}
    controles=[]
    for arco,p,r in estaciones:
        exigir(r>0.,'Radio nulo o negativo en la descendente anterior.')
        dist=distancia(p,cuerpo)
        exigir(.30*r<dist<1.05*r,'La estación '+str(arco)+' no corresponde a la superficie 1081.')
        controles.append(dist)
    return controles
def revisar(d,proyecto=None):
    exigir(d['formato']==1 and d['unidades']=='cm','Formato de muestra inesperado.')
    obj=d['piezas']
    exigir(set(obj)=={str(i)for ids in ATLAS.values()for i in ids},'Falta alguna pieza.')
    for num,x in obj.items():
        a=x['vert']
        exigir(a and x['tri'] and all(len(y)==3 and all(math.isfinite(b)for b in y)for y in a),'Vértices inválidos en '+num)
        exigir(all(len(y)==3 and 0<=min(y)<=max(y)<len(a)for y in x['tri']),'Triángulo fuera de rango en '+num)
    for izq,der in [(893,884),(1291,1329),(565,689),(556,661)]:
        for pieza,lado in [(izq,1),(der,-1)]:
            xs=obj[str(pieza)]['vert']
            exigir(lado*sum(x[0]for x in xs)/len(xs)>0,'Se invirtió el lado de '+str(pieza))
    raiz=d['alta'][0][:3]
    der=d['pared']['884']['original'][0]
    exigir(raiz==d['pared']['893']['original'][0] and raiz==[4.016,.212,57.2],'La raíz no corresponde al caso izquierdo 07.')
    sup={str(i):round(distancia(raiz,obj[str(i)]),6)for i in (893,1291,884,1329)}
    exigir(sup['893']<.03 and sup['1291']<.21 and min(sup['884'],sup['1329'])>4,'La raíz no se localiza en las piezas previstas.')
    tronco=d['subclavia']
    separacion=min(segmento(raiz,a[:3],b[:3])-min(a[3],b[3])for a,b in zip(tronco,tronco[1:]))
    exigir(separacion<0,'La raíz queda fuera del tubo superior del modelo.')
    proy={}
    for toma,signo in [('frente',1),('desde_dentro',-1)]:
        cam=d['camaras'][toma]
        marca=proyectar(raiz,cam)
        eje=proyectar([0.,raiz[1],raiz[2]],cam)
        derecho=proyectar(der,cam)
        exigir(signo*(marca[0]-eje[0])>0 and signo*(eje[0]-derecho[0])>0,'Vista reflejada o giro incorrecto en '+toma)
        proy[toma]={'raiz_xy':red(marca),'eje_xy':red(eje),'respecto_al_eje':'derecha'if signo>0 else'izquierda'}
    exigir(len(d['da'])==75 and all(a[0]<b[0]for a,b in zip(d['da'],d['da'][1:])),'Arco coronario desordenado.')
    exigir(d['lesion']==5.275 and d['union_da']==7.20 and d['lesion']<d['union_da'],'Cambió la relación placa–unión de la edición 07.')
    exigir(math.dist(d['salida_alta'],[2.959,1.941,54.2])<1e-7,'Cambió el empalme superior de la 893.')
    exigir(abs(distancia(d['salida_alta'],obj['893'])-.1387373)<1e-5,'El empalme superior se separó de la malla 893.')
    m=obj['1081']
    puntos=tuple((s,tuple(p),rad)for s,p,delta,rad in d['da'])
    indice=next((i for i,item in enumerate(puntos)if item[0]==d['union_da']),None)
    exigir(indice is not None,'Falta la estación de unión de la 1081.')
    controles=correspondencia(tuple(map(tuple,m['vert'])),tuple(map(tuple,m['tri'])),puntos)
    exigir(abs(controles[indice]-.1176873654)<1.e-5,'La distancia de la estación 7,20 a la malla 1081 cambió.')
    movimiento=[]
    for i in range(21):
        u=i/20
        exigir(math.dist(en_pared(d,1,57.2,u),raiz)<1e-8 and math.dist(en_pared(d,-1,56.7,u),der)<1e-8,'Se soltó el origen durante la apertura.')
        for lado in (-1,1):
            q=en_pared(d,lado,46.43,u)
            exigir(q[0]*lado>0 and (i==0 or abs(q[0])>abs(en_pared(d,lado,46.43,(i-1)/20)[0])),'Movimiento de pared incoherente.')
        alta,baja,centro=encuentro(d,u,0.)
        exigir(math.dist(centro,baja[-1][1])<1e-8 and math.dist(alta[-1][1],baja[0][1])<1e-8,'Se abrió la unión en el latido.')
        exigir(math.dist(raiz,alta[0][1])<1e-8 and math.dist(encuentro(d,u,1.)[1][-1][1],centro)>.2,'Extremo distal sin desplazamiento propio.')
        exigir(all(p[3]>0 for p in alta+baja),'Radio inválido.')
        axis,radio=muestra(d['da'],d['union_da'],u)
        exigir(abs(math.dist(axis,centro)-radio)<1e-9,'La punta debe alcanzar la superficie de la descendente anterior.')
        movimiento.append(centro)
    exigir(math.dist(movimiento[0],movimiento[-1])>.10,'La unión quedó fija.')
    if proyecto is not None:
        exigir((proyecto/'AnatomyAstra.uproject').is_file(),'Usá la raíz de AnatomyAstra.uproject.')
        for archivo,s in d['archivos'].items():
            exigir((proyecto/archivo).resolve().is_relative_to(proyecto.resolve()),'Ruta inválida en la muestra.')
            exigir(sha(proyecto/archivo)==s,'Cambió el archivo de la edición 07 · '+archivo)
        exigir(piezas(proyecto)==obj,'La triangulación no coincide con Fuente.')
    return dict(piezas=len(obj),triangulos=sum(len(o['tri'])for o in obj.values()),entrada_izquierda_cm=raiz,
        distancias_a_superficies_cm=sup,margen_sobre_radio_de_referencia_cm=round(-separacion,6),
        vistas=proy,estaciones_contrastadas=len(controles),distancia_eje_a_1081_cm=round(controles[indice],6),estados_comprobados=21,centro_union_en_reposo_cm=red(movimiento[0]),
        centro_union_en_contraccion_cm=red(movimiento[-1]),archivos_del_proyecto_contrastados=len(d['archivos'])if proyecto else 0,
        limite='Controles geométricos del modelo docente. Las distancias a superficies no miden flujo ni demuestran una unión vascular estanca.')
def estado(d,pulso,libre,apertura):
    curvas=encuentro(d,pulso,libre)
    def camino(cs):return [red(p)+[round(r,6)]for p,r in cs]
    return {'unidades':'cm','pulso':pulso,'libre':libre,'apertura':apertura,'entrada':red(curvas[0][0][1]),'empalme':red(curvas[0][-1][1]),
            'destino':red(curvas[-1]),'punta':red(curvas[1][-1][1]),'placa':red(muestra(d['da'],d['lesion'],pulso)[0]),
            'coronaria':camino(muestra(d['da'],11.24*i/192,pulso)for i in range(193)),
            'injerto':camino(recorrer(curvas,i/192)for i in range(193)),
            'pared_izquierda':[red(en_pared(d,1,57.2-18.*i/192,apertura))for i in range(193)],
            'pared_derecha':[red(en_pared(d,-1,56.7-17.5*i/192,apertura))for i in range(193)],
            'limite':'La posición original y el injerto son dos representaciones de la misma arteria. Mostrar una por vez. El pulso actúa en las curvas, no deforma estas mallas de reposo.'}

def cabecera(d,estado):
    """Ejemplo C++17. Los índices de cada pieza son locales al comienzo de sus vértices."""
    yield '// Anatomy Astra 07 - cm. BodyParts3D, (C) The Database Center for Life Science, CC BY 4.0.'
    yield '// https://dbarchive.biosciencedbc.jp/data/bodyparts3d/LATEST/README_e.html'
    yield '// Adapted axes, triangular winding, selection and illustrative centerlines. Teaching use.'
    yield '#pragma once\nnamespace MuestraAstra {\nstruct XYZ { double x,y,z; };\nstruct XYZR { double x,y,z,r; };'
    yield 'struct Tri { unsigned a,b,c; };\nstruct Pieza { unsigned id,vert0,nv,tri0,nt; };'
    def item(t):return '{'+','.join(str(v) for v in t)+'},'
    grupos=[];nv=nt=0
    yield 'inline constexpr XYZ Vertices[] = {'
    for k,m in d['piezas'].items():
        grupos.append((int(k),nv,len(m['vert']),nt,len(m['tri'])))
        nv+=len(m['vert']);nt+=len(m['tri'])
        for p in m['vert']:yield item(p)
    yield '};\ninline constexpr Tri Caras[] = {'
    for m in d['piezas'].values():
        for t in m['tri']:yield item(t)
    yield '};\ninline constexpr Pieza Piezas[] = {'
    for g in grupos:yield item(g)
    yield '};'
    for c in ['injerto','coronaria','pared_izquierda','pared_derecha']:
        yield 'inline constexpr '+('XYZR' if len(estado[c][0])==4 else 'XYZ')+' '+c+'[] = {'
        for p in estado[c]:yield item(p)
        yield '};'
    yield '} // MuestraAstra'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--proyecto',type=Path,help='Raíz que contiene AnatomyAstra.uproject. Solo lectura.')
    p.add_argument('--verificar',action='store_true',help='Comprobar piezas, raíz, dos cámaras y latido.')
    p.add_argument('--pulso',type=float,default=0.,help='Fracción de contracción del modelo, de 0 a 1.')
    p.add_argument('--libre',type=float,default=0.,help='Punta unida (0) o en exposición (1).')
    p.add_argument('--apertura',type=float,default=0.,help='Posición de las dos arterias antes de la movilización.')
    p.add_argument('--exportar',type=Path,help='Crear un archivo nuevo .inl (C++17) o .json (solo curvas).')
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    try:
        d=leer(BASE/'assets/anatomia.json')
        exigir(all(0<=x<=1 for x in [a.pulso,a.libre,a.apertura]),'Usá valores de 0 a 1.')
        r=revisar(d,a.proyecto)
        e=estado(d,a.pulso,a.libre,a.apertura)
        r['estado']={x:e[x]for x in ['pulso','libre','apertura','entrada','empalme','destino','punta','placa']}
        if a.exportar:
            dest=a.exportar
            exigir(dest.suffix.lower()in ('.json','.inl'),'El destino debe terminar en .json o .inl.')
            exigir(not dest.resolve().is_relative_to(BASE),'Elegí una salida fuera de la skill.')
            contenido=json.dumps(e,ensure_ascii=False)if dest.suffix.lower()=='.json'else '\n'.join(cabecera(d,e))
            with dest.open('x',encoding='utf-8',newline='\n')as f:f.write(contenido+'\n')
            r['archivo']=str(dest)
        if a.json:print(json.dumps(r,indent=2,ensure_ascii=False))
        else:
            print(r['piezas'],'piezas ·',r['triangulos'],'triángulos · 21 estados ·',r['archivos_del_proyecto_contrastados'],'archivos externos contrastados')
            print('1291 → 893 → 1081   ·   coordenadas del atlas en cm')
            for k,t in r['vistas'].items():print(k.replace('_',' '),' · ',t['respecto_al_eje'],'del eje del paciente en pantalla')
            print('Origen',e['entrada'],'· Punta',e['punta'],'· Objetivo',e['destino'])
            print(r['limite'])
            if a.exportar:print('Creado',a.exportar)
    except (OSError,ValueError,KeyError,TypeError,IndexError,struct.error,ZeroDivisionError) as exc:p.error(str(exc))
if __name__=='__main__':main()
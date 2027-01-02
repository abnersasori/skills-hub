"""Constructor de ofertas desde paredes, reservas y huellas. Ningún mueble tiene posiciones precargadas."""
from grafo.plano import CAT,vanos
from grafo.distribucion import candidatos,contexto,conflicto,pareja,ponderar,colocar
from grafo.verificacion import navegacion,hojas
from grafo.programa import complementos
from grafo.escena import Obra
from grafo.versiones import parametros
from grafo.volumen import cajas
import itertools,math
from partir import agrupar

def comparar_kitchen(pl,esc,g):
    o=Obra('Verificación provisional',parametros(g))
    complementos(o,pl,esc)
    regs=o.doc['complementos'];bajos=[z['caja']for z in regs if not z['superior']]
    ok=navegacion(pl,esc,300,obstaculos=bajos,recogidas=True)
    if not all(ok['ambientes'].values())or not all(ok['servicio'].values()):return None
    altos=[z for z in regs if z['superior']]
    m=sum(z['hasta_mm']-z['desde_mm']for z in regs if not z['superior'])
    if not altos or m<600:return None
    return {'altos':len(altos),'bajos':len(bajos),'apoyo_mm':round(m),'tramos':regs}

def rotulo(alt,claves=None):
    return {n:z['propuesta']for n,z in alt['esc'].items()if not claves or n in claves}
def clave(alt,claves):return tuple(tuple(alt['esc'][n]['propuesta']) for n in claves)
def errores_ruta(p,esc):
    r=navegacion(p,esc,300,recogidas=True)
    return [k for k,ok in {**r['ambientes'],**r['servicio']}.items()if not ok]
def preparar_zona(p,g,nombre):
    amb=p['zonas'][nombre];hs=contexto(p)[nombre]
    lista=[k for k in CAT if CAT[k][-1]==nombre]
    pesos={**parametros(g)['geometria']['pesos'],'fidelidad':0}
    puertas=[v for v in vanos(p) if v['tipo']=='puerta']
    opciones=[]
    for ext in (False,True):
        pools={}
        for k in lista:
            vec=[]
            for z in candidatos(k,['N',50,0],amb,hs,ext):
                x,y,w,h=z['caja'];l,t,an,al=amb
                if any(hojas(v,{k:z['caja']})for v in puertas):continue
                if k in ('estufa','nevera','vitrina') and min(x-l,y-t,l+an-x-w,t+al-y-h)<96:continue
                # Si existe una ventana de la cocina, preferir el lavado en su eje.
                ventana=max([max(0,1-math.dist(z['centro'],(u['cx'],u['cy']))/1700)for u in hs if u['tipo']=='ventana']or[0])
                z['nota']=ponderar(z['criterios'],pesos)+(.72*ventana if k=='fregadero'else 0.)
                vec.append(z)
            pools[k]=sorted(vec,key=lambda x:-x['nota'])
        orden=sorted(lista,key=lambda k:(len(pools[k]),-CAT[k][0]*CAT[k][1],k))
        haz=[(0.,[])]
        for k in orden:
            propuestas=[]
            for v,ant in haz:
                for obj in pools[k]:
                    if any(conflicto(obj,s)for s in ant):continue
                    if any(choque_real(obj,s)for s in ant):continue
                    valor=v+obj['nota']+sum(pareja(obj,s)for s in ant)*.68
                    propuestas.append((valor,ant+[obj]))
            propuestas.sort(key=lambda par:-par[0])
            # Diversidad por orientación al podar. La valoración no tiene una cocina de referencia.
            vistos={};haz=[]
            for v,grupo in propuestas:
                c=''.join(h['propuesta'][0]for h in grupo)
                if vistos.get(c,0)>=(24 if ext else 12):continue
                haz.append((v,grupo));vistos[c]=vistos.get(c,0)+1
                if len(haz)>=(160 if ext else 65):break
            if not haz:break
        if not haz:continue
        # Filtrar rutas en la planta real. No se envía al modelo una solución predeterminada.
        # Alternar las orientaciones y los centros que ya pasaron la prueba de reserva.
        def diversidad(haz):
            ordenados=[];parcial=list(haz)
            while parcial:
                def diferencias(h):
                    if not ordenados:return h[0]
                    centros={z['id']:z['centro']for z in h[1]}
                    return h[0]+min(sum(min(2200,math.dist(centros[z['id']],z['centro'])) for z in s[1])/2350 for s in ordenados)
                elegido=max(parcial,key=diferencias);parcial.remove(elegido);ordenados.append(elegido);yield elegido
        for coste,zs in diversidad(haz):
            esc={q['id']:q for q in zs}
            if errores_ruta(p,esc):continue
            alt=dict(esc=esc,nota=round(coste,4))
            if nombre=='cocina':
                c=comparar_kitchen(p,esc,g)
                if not c:continue
                alt['complementos']=c
                alt['nota']+=min(.95,c['apoyo_mm']/4800)
            opciones.append(alt)
            if len(opciones)>=15:break
        if opciones:break
    if not opciones:raise ValueError('El muestreo no encontró una opción conectada en '+nombre)
    opciones.sort(key=lambda q:-q['nota'])
    # Una posición con muchos vecinos y una elección estrecha se resuelven antes.
    distintos={n:len(set(clave(i,[n])for i in opciones)) for n in lista}
    agenda=sorted(lista,key=lambda k:(-distintos[k],-CAT[k][0]*CAT[k][1],k))
    return opciones,agenda,dict(candidatos={k:len(u)for k,u in pools.items()},alternativas_validas=len(opciones),
            diferentes=distintos,busqueda_ampliada=ext)
def choque_real(a,b):
    # Margen para molduras y tiradores entre familias. Frente y cuerpo siguen sujetos al programa.
    from grafo.distribucion import inter
    holgura=48 if any(x['zona']=='cocina' for x in (a,b)) else 15
    return inter(a['caja'],b['caja'],-holgura)
def dividir(zona,agenda,opciones,ctx=2048):
    filas=[]
    for n in agenda:
        distintos=len(set(clave(z,[n])for z in opciones))
        # Una reserva de cocina cambia qué bases y altos pueden crecer alrededor de ella.
        conflictos={'encimera'} if zona=='cocina' and n in ('estufa','fregadero','nevera') else set()
        filas.append((n,86,18,distintos,conflictos))
    return list(agrupar(filas,ctx,685,8.0))
def separar(opciones,grupo,limite=3):
    elegidas=[];unicas=set()
    for z in opciones:
        cod=clave(z,grupo)
        if cod not in unicas:elegidas.append(z);unicas.add(cod)
    if len(elegidas)<=limite:return elegidas
    resultado=elegidas[:1]
    def dist(a,b):
        return sum(math.dist(a['esc'][k]['centro'],b['esc'][k]['centro'])+500*(a['esc'][k]['normal']!=b['esc'][k]['normal']) for k in grupo)
    while len(resultado)<limite:
        z=max(elegidas,key=lambda q:min(dist(q,p)for p in resultado))
        if z in resultado:break
        resultado.append(z)
    return resultado

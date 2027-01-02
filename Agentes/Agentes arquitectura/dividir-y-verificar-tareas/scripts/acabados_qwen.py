"""Elecciones de superficie del modo autónomo. El catálogo viene de la biblioteca local."""
import random
from local2b import enum, obj, guardar
from grafo_tareas import LOTES as lotes
from grafo.variantes import asignacion
from grafo.escena import archivo_mapa,paleta
from grafo.versiones import parametros,inicial
from grafo import firma
from copy import deepcopy
from collections import Counter
# Los alias que empiezan por @ usan el material ya encapsulado en la paleta de la aplicación.
opciones={
'frentes':{'laca greige':'@greige','teca vertical':'fd-a0186556dbf3','laca blanca mate':'fd-b0fa248f7185','nogal':'@nogal','roble':'@roble'},
'tiradores':{'latón':'@laton','inox cepillado':'@inox','negro satinado':'acero-pintado-negro','latón envejecido':'laton-envejecido'},
'encimera':{'granito negro':'fd-c69a6ddf8e2a','cuarzo blanco':'fd-c6ae343f8643','granito claro':'fd-709f23dedf9e','calacatta oro':'@piedra_oro'},
'azulejos':{'esmalte satinado':'@fachaleta','azulejo salvia':'fd-e7ae61de1c54','cuarzo blanco':'fd-506d8929f2eb'},
'piso':{'nogal':'@nogal','madera clara':'fd-c2bb5a5d81ce','roble':'@roble','porcelanato madera':'fd-ccf2f19534e5','concreto pulido':'piso-concreto-pulido'},
'sofa':{'tejido salvia':'@salvia','tejido terracota':'@arcilla','tejido arena':'@tapiz','tejido lino':'@lino','cuero café':'cuero-cafe'},
'mesa':{'teca':'fd-07ca13efaa79','roble':'@roble','nogal':'@nogal','madera clara':'fd-c2bb5a5d81ce'},
'manta':{'lino claro':'@lino','terracota':'@arcilla','verde salvia':'@salvia','tabaco':'@manta'}}
def obtener(banco,clave):
    return deepcopy(banco[clave[1:]])if clave.startswith('@')else asignacion(clave)
def catalogo():
    banco=paleta(parametros(inicial())['materia'])
    out={}
    for k,d in opciones.items():
        out[k]={}
        for x,ref in d.items():
            m=obtener(banco,ref)
            for path in m.get('mapas',{}).values():archivo_mapa(path)
            out[k][x]=dict(clave=ref,fuente=m['fuente'],r=m['rugosidad'],metal=m['metal'],mapas=list(m.get('mapas',{})),huella=firma(m))
    return out
def zona(p,modulos):
    m=p['m'];g=p['grupo'];f=p['clase'];d=sorted(p['d'])
    if f=='piso'and m=='roble':return 'piso'
    if f=='muro'and m=='fachaleta':return 'azulejos'
    if g=='sofa' and m=='tapiz':return 'sofa'
    if g=='comedor' and m in ('roble','nogal'):return 'mesa'
    if g in ('cama','cama_2')and m=='manta':return 'manta'
    if g in modulos:
        if m=='greige' and g!='vitrina'and d[0]<=19:return 'frentes'
        if m=='laton'and p['tipo']=='caja' and d[:2] in ([10,11],[10,10],[13,14],[12,13],[12,14]):return 'tiradores'
        if m=='piedra_oro':return 'encimera'
def preparar(s,doc):
    pal=paleta(parametros(inicial())['materia']);banco=catalogo()
    guardar(s.out/'catalogo.json', banco)
    # Misma oferta completa. Orden pseudoaleatorio reproducible por plano y campo.
    rng=random.Random(int(s.ficha['planta'][:16],16));elegidas={};pasos=[];menus={}
    for j,lote in enumerate(lotes):
        propuestas={}
        for k in lote:
            vals=list(opciones[k])
            if hasattr(s,'filtrar_materiales'):vals=s.filtrar_materiales(k,vals)
            rng.shuffle(vals);propuestas[k]=vals;menus[k]=vals
        msg=(f'Pedido: {s.meta}\nElegí solo acabados del catálogo. Buscá variedad y coherencia. Ya elegiste: '+
             (', '.join(k+' '+v for k,v in elegidas.items())or 'ninguno')+'.\nDecidí solo estas dos superficies:\n'+
             '\n'.join(k+' = '+', '.join(vs) for k,vs in propuestas.items())+
             '\nLa mesa es del comedor y la manta es del dormitorio. Usá exactamente los nombres disponibles.')
        eleccion=s.pedir('materiales-'+str(j+1),msg,obj(**{k:enum(v)for k,v in propuestas.items()}),salida=86)
        s.agenda.confirmar('materiales-'+str(j+1),consulta=s.n,eleccion=eleccion)
        elegidas.update(eleccion);pasos.append(dict(consulta=s.n,respuesta=eleccion))
        guardar(s.out/'acabados.json',dict(seleccion=elegidas,menus=menus,pasos=pasos))
    antes=doc['huella_geometria'];cambios=Counter();cuenta=Counter()
    modulos={a['id']for a in doc['complementos']}|{'fregadero','vitrina'}
    origenes={};mats=doc['materiales']
    for k,x in elegidas.items():
        ref=opciones[k][x]
        m=obtener(pal,ref)
        if firma(m)!=banco[k][x]['huella']:raise ValueError('Cambió el material '+x)
        clave=ref[1:] if ref.startswith('@') else k+'_'+ref
        if clave not in mats:mats[clave]=m
        origenes[k]=clave
    for p in doc['piezas']:
        k=zona(p,modulos)
        if not k:continue
        mat=origenes[k]
        cuenta[k]+=1;cambios[k]+=int(p['m']!=mat);p['m']=mat
    if set(cuenta)!=set(opciones):
        raise ValueError('Faltan superficies en la escena: '+str(sorted(set(opciones)-set(cuenta))))
    if firma([{k:v for k,v in it.items()if k!='m'}for it in doc['piezas']])!=antes:raise RuntimeError('Una asignación cambió una pieza')
    usados={p['m']for p in doc['piezas']}
    doc['materiales']={k:m for k,m in mats.items()if k in usados}
    doc['huella_acabados']=firma(doc['materiales'])
    informe=dict(seleccion=elegidas,menus=menus,pasos=pasos,materiales=origenes,asignaciones=cuenta,cambios=cambios,
        detalle={k:banco[k][v]for k,v in elegidas.items()},geometria=antes,apariencia=doc['huella_acabados'],
        asignacion=firma([(p['grupo'],p['m'])for p in doc['piezas']]))
    doc['seleccion_qwen']=informe
    guardar(s.out/'acabados.json',informe)
    s.evento('Acabados decididos por Qwen',consultas=len(pasos),elementos=sum(cuenta.values()),materiales=len(mats))

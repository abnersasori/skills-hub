"""Una orden, un proceso local, un estado por decisión y verificación independiente de malla."""
import sys,os,math,itertools
from local2b import *
sys.path.insert(0,str(LIB))
from grafo.versiones import inicial,INICIAL,actualizar,parametros
from grafo import firma
from grafo.plano import CAT,NOMBRES,dibujar
from grafo.escena import habitacion
from grafo.volumen import validar_detalle
from grafo.verificacion import verificar_escena,navegacion
from grafo.malla import empaquetar,leer_glb
from opciones_casa import preparar_zona,dividir,separar,clave,rotulo,errores_ruta
from planta_imagen import leer_png
from vistas_qwen import vista,resumen

def oferta(s,p,zona,estado,acciones,claves,pendientes,ultimo,rectificar=''):
    menu={'ABC'[i]:rotulo(z,claves)for i,z in enumerate(acciones)}
    if len(acciones)==1:
        return 0,dict(autor='restricciones',codigo='A',oferta=menu)
    foto=s.out/f'vista-{s.n+1:02}.png'
    vista(p,estado,zona,acciones,claves).save(foto)
    msg=('Meta original\n'+s.meta+'\n'+
         f'Estado actualizado: {len(estado)}/{len(CAT)} grupos. Pendientes: '+', '.join(pendientes)+'. '+ultimo+'\n'+
         f'Ahora decidí solo para {NOMBRES[zona]}. Arriba a la izquierda aparece la planta actual. Verde ya colocado. Naranja propuesta. Azul ventana. La raya amarilla indica frente. '+
         'Elegí una vista admisible. Buscá circulación y uso cómodo. '+
         'Los números son '+', '.join(str(i+1)+'='+v for i,v in enumerate(claves))+'. N arriba. O oeste. '+
         'Opciones [pared, porcentaje, retiro extra mm]: '+jsonp(menu)+'\n'+rectificar)
    ret=s.pedir(zona,msg,obj(codigo=enum(menu),criterio=enum(['paso','luz','proximidad','privacidad','alineacion'])),foto,65)
    return 'ABC'.index(ret['codigo']),dict(autor=M,oferta=menu,imagen=foto.name,**ret)

def revisar(p,e,g):
    rev=verificar_escena(p,e,300,recogidas=True)
    doc=habitacion(p,e,g)
    detalle=validar_detalle(doc,e)
    mod=doc['complementos'];bases=[z['caja']for z in mod if not z['superior']]
    nav=navegacion(p,e,300,obstaculos=bases,recogidas=True)
    entera=navegacion(p,e,300,obstaculos=bases,recogidas=False)
    mal=[k for k,v in {**nav['ambientes'],**nav['servicio']}.items()if not v]
    armarios=dict(bajos=len(bases),altos=len(mod)-len(bases),encimera_mm=round(sum(z['hasta_mm']-z['desde_mm']for z in mod if not z['superior'])))
    aprobado=bool(rev['aceptado']and detalle['cumple']and not mal and all(armarios.values()))
    reporte=dict(aprobado=aprobado,programa=rev,detalle=detalle,integrados=armarios,accesos=nav,con_sillas_desplegadas=entera,
        requieren_recoger=[k for k,v in entera['servicio'].items() if not v and nav['servicio'][k]],sin_ruta=mal)
    return doc,reporte
def problemas(r):
    items=[*r['sin_ruta']]
    for a in r['programa']['incidencias']+r['detalle']['riesgos_de_giro']:
        items.extend([a.get('id'),a.get('mueble')])
    for aviso in r['detalle']['riesgos']:items.extend(aviso['par'].split(' · '))
    return list(dict.fromkeys(CAT[k][-1]if k in CAT else k for k in items if k in CAT or k in NOMBRES))

def ejecutar(destino,encargo,inicio,fin,adjunto=None,cliente=False,comparar_elecciones=False):
    archivo=Path(adjunto) if adjunto else FUENTE/'plano-vacio.png'
    if not encargo.strip()or len(encargo)>670:raise ValueError('La meta debe tener entre 1 y 670 caracteres.')
    with Sesion(destino,encargo,inicio,fin,'cliente'if cliente else 'vivienda',2048)as s:
        ficha=leer(FUENTE/'ficha-lamina.json')
        if sha(FUENTE/'muebles.png')!=ficha['archivo']or sorted(v['medida']for v in ficha['dibujos'])!=sorted(z[:3]for z in CAT.values()):
            raise ValueError('El inventario del motor no coincide con las dimensiones de la lámina.')
        s.ficha.update(politica=('Qwen tras filtrar'if comparar_elecciones else 'primera admisible')if cliente else 'Qwen visual',planta=sha(archivo),lamina=ficha['archivo'],catalogo=sha(FUENTE/'ficha-lamina.json'),grafo=INICIAL,
           procedencia='El PNG es la única planta. OCR de rótulos y cotas. La ficha de la lámina aporta las dimensiones. La biblioteca define las familias por ambiente, las reservas y las preferencias. Ninguna coordenada de mobiliario forma parte del encargo.',
           fuentes={k.name:sha(k)for k in (LIB/'grafo').glob('*.py')})
        guardar(destino/'encargo.json',s.ficha)
        s.evento('Leer muros, cotas y giros del PNG')
        p,info=leer_png(archivo)
        guardar(destino/'plano-detectado.json',p);guardar(destino/'lectura.json',info)
        g=inicial()
        if firma(g)!=INICIAL:raise ValueError('La biblioteca cambió su grafo inicial.')
        requisitos={}
        if cliente:
            from cliente import pedir_cliente,filtrar,acabado_cocina,alias
            from inspeccion import observar
            requisitos=pedir_cliente(s)
        mapa={};esfuerzo={};planes={}
        for n in p['zonas']:
            if not any(x[-1]==n for x in CAT.values()):continue
            op,orden,met=preparar_zona(p,g,n)
            if cliente:
                op=filtrar(n,op,requisitos)
                met['disponibles_con_pedido']=len(op)
            cortes=dividir(n,orden,op,s.ctx);mapa[n]=op
            esfuerzo[n]=met;planes[n]=cortes
        guardar(destino/'descomposicion.json',dict(analisis=esfuerzo,grupos=planes))
        s.evento('Plan calculado',zonas=len(p['zonas']),huecos=sum(info['vanos'].values()),decisiones=sum(map(len,planes.values())))
        estado={};bitacora=[];ultimo='Se leyeron las medidas del PNG.';confirmadas={}
        def registrar():
            guardar(destino/'estado.json',dict(meta=encargo,propuestas={k:v['propuesta']for k,v in estado.items()},faltan=[n for n in CAT if n not in estado],historial=bitacora))
        registrar()
        def decidir(n,claves,opts,tipo,alerta=''):
            nonlocal ultimo
            pool=list(opts)
            for intento in range(3):
                if not pool:raise ValueError('Agotadas las alternativas en '+n)
                propuestas=separar(pool,claves)
                pendientes=[k for k in CAT if k not in estado]
                anterior={k:v['propuesta']for k,v in estado.items()}
                try:
                    if cliente and not comparar_elecciones:
                        j=0
                        reg=dict(autor='primera admisible' if len(propuestas)>1 else 'restricciones',codigo='A',
                            oferta={'ABC'[i]:rotulo(z,claves)for i,z in enumerate(propuestas)})
                    else:
                        j,reg=oferta(s,p,n,estado,propuestas,claves,pendientes,ultimo,alerta)
                except Rechazo as ex:
                    alerta=str(ex);s.evento('Respuesta rechazada',motivo=alerta)
                    if len(claves)>1:
                        mid=len(claves)//2
                        pool=decidir(n,claves[:mid],pool,'división por rechazo',alerta)
                        return decidir(n,claves[mid:],pool,'división por rechazo',alerta)
                    continue
                z=propuestas[j];actualizar_escena={k:z['esc'][k]for k in claves}
                union={**estado,**actualizar_escena}
                errores=errores_ruta(p,union)
                reg.update(zona=n,grupo=claves,corte=tipo,antes=anterior,instante=s.tiempo(),obstaculos=errores,aceptado=not errores)
                bitacora.append(reg)
                if errores:
                    alerta='Se perdió el acceso a '+', '.join(errores)+'. Elegí de nuevo.'
                    pool=[a for a in pool if clave(a,claves)!=clave(z,claves)]
                    s.evento('Descartada por circulación',afectados=errores);registrar();continue
                estado.update(actualizar_escena);registrar()
                ultimo='Último control: '+', '.join(claves)+' con paso comprobado.'
                s.evento('Comprobado · '+NOMBRES[n],opcion=reg['codigo'],origen=reg['autor'],grupos=len(estado))
                return [a for a in pool if clave(a,claves)==clave(z,claves)]
            raise ValueError('Revisión inconclusa en '+n)
        # Primero la zona con mayor número de decisiones acopladas. El desempate depende del muestreo.
        for n in sorted(mapa,key=lambda z:(-len(planes[z]),sum(esfuerzo[z]['candidatos'].values()))):
            bolsa=mapa[n]
            for claves,razon,nt,bits in planes[n]:
                bolsa=decidir(n,claves,bolsa,razon)
            confirmadas[n]=bolsa[0]
        if set(estado)!=set(CAT):raise ValueError('El inventario quedó incompleto')
        for vuelta in range(4):
            s.evento('Validar geometría, puertas y recorridos',revision=vuelta+1)
            doc,test=revisar(p,estado,g)
            guardar(destino/f'control-{vuelta+1}.json',test)
            if test['aprobado']:break
            revisar_z=problemas(test)
            if not revisar_z or vuelta>=3:break
            for n in revisar_z:
                if n not in mapa:continue
                claves=[k for k,v in estado.items()if v['zona']==n]
                alternativas=[z for z in mapa[n]if clave(z,claves)!=clave(confirmadas[n],claves)]
                mapa[n]=alternativas
                s.evento('Reabrir habitación afectada',zona=n)
                mensaje='El control de espacio rechazó la propuesta anterior. '+jsonp(test['detalle']['riesgos'][:1]or test['programa']['incidencias'][:1]or test['sin_ruta'][:1])
                confirmadas[n]=decidir(n,claves,alternativas,'revisión geométrica',mensaje)[0]
        guardar(destino/'auditoria.json',test)
        if not test['aprobado']:raise ValueError('Hay conflictos pendientes en auditoria.json. Se conservó el avance.')
        final=destino/'planta-final.png'
        resumen(p,estado,tramos=doc['complementos'],ancho=560).save(final)
        # Cierre perceptivo. Nunca sustituye a las comprobaciones geométricas.
        msg='Meta original\n'+encargo+'\nVes el estado actual. Se incluyeron los 18 grupos. Verde muebles, ocre bajos y encimera. Elegí qué ambiente merece un primer plano para explicar el diseño. Cerrá la revisión del conjunto.'
        if cliente:
            if 'pared_estufa'in requisitos and estado['estufa']['propuesta'][0]!=alias[requisitos['pared_estufa']]:
                raise ValueError('La pared medida de la estufa no coincide con el pedido.')
            cambios=acabado_cocina(doc,requisitos)
            s.evento('Aplicar acabados y comprobar forma',componentes_con_cambio=cambios)
            remate=observar(s,p,estado,doc)
            if not remate['coincide']:s.evento('Aviso · La imagen y la geometría discrepan. Se conserva la posición medida.')
        else:
            remate=s.pedir('conjunto',msg,obj(detalle=enum(list(mapa)),enfoque=enum(['circulacion','almacenamiento','luz','privacidad'])),final,66)
        guardar(destino/'decision.json',dict(distribucion={k:v['propuesta']for k,v in estado.items()},enfoque=remate))
        s.evento('Construir y volver a leer el GLB',piezas=len(doc['piezas']))
        guardar(destino/'escena.json',doc)
        dibujar(p,destino/'planta.svg',estado)
        glb=destino/'modelo.glb'
        mesh=empaquetar(doc,glb,True)
        grupos=set();nt=0
        for node,coords,norm,tex,indices in leer_glb(glb):
            grupos.add(node['grupo']);nt+=len(indices)
        if not set(CAT)<=grupos or nt!=mesh['triangulos']or firma(glb)!=mesh['huella']:
            raise ValueError('Malla de salida incompleta.')
        finales={'estado':'verificado'if time.monotonic()<=fin else 'fuera de plazo','consultas':s.n,'total_s':s.tiempo(),'modelo':mesh,
               'piezas':len(doc['piezas']),'integrados':test['integrados'],'zonas':len(p['zonas']),'huecos':sum(info['vanos'].values()),'muebles':len(estado),
               'decisiones_qwen':sum(r['autor']==M for r in bitacora),'forzadas':sum(r['autor']=='restricciones' for r in bitacora),'primera':sum(r['autor']=='primera admisible' for r in bitacora),
               'detalle_visual':remate,'respuesta':f"Casa de {len(p['zonas'])} zonas. {len(estado)} grupos, {len(doc['complementos'])} tramos de cocina. Ver archivos y auditoría.",
               'alcance':'Envolventes y circulación por etapas. Programa y muebles de la biblioteca. Sin dimensionar instalaciones, encuentros internos ni mecanismos de gabinete.'}
        if cliente:
            finales.update(preferencias=requisitos,cambios_material=cambios)
            finales['respuesta']+=' Estufa al '+remate['medida']+'. '+('La lectura visual coincide.' if remate['coincide']else 'La lectura visual discrepa. Se informa la pared medida en el modelo.')
        guardar(destino/'resultado.json',finales)
        s.evento('Terminado',segundos=finales['total_s'],estado=finales['estado'])
        if finales['estado']!='verificado':raise TimeoutError('El montaje terminó fuera de tiempo.')
        return finales

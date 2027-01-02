"""Ubicación por turnos. El modelo decide a quién ubicar y escribe pared y porcentaje.
El motor nunca acepta ni retoca una pose rechazada. Se registran los dominios y las correcciones de cada paso."""
import math,random,time
import criterios_pedido as cr
from casa_qwen import CAT,NOMBRES,INICIAL,leer_png,inicial,firma,errores_ruta,revisar,problemas,empaquetar,leer_glb,dibujar,resumen
from local2b import M,LIB,FUENTE,sha,guardar,leer,jsonp,obj,enum,Sesion,Rechazo,Path
from grafo.distribucion import colocar,contexto,fija,conflicto
from grafo.plano import vanos,segmentos
from grafo.verificacion import hojas
from opciones_casa import choque_real,comparar_kitchen

def barajar(xs,semilla):
    s=list(xs);random.Random(semilla).shuffle(s);return s

def entero(a,b):return dict(type='integer',minimum=a,maximum=b)

def datos_huecos(amb,hs):
    x,y,w,h=amb
    for q in hs:
        l=('N' if q['cy']==y else 'S') if q['horizontal']else ('O' if q['cx']==x else 'E')
        a=x if q['horizontal']else y
        yield f"{q['tipo']} {l} {q['desde']-a} a {q['hasta']-a}"+(f", antepecho {q['base']}" if q['tipo']=='ventana'else '')

def contrato(p,g):
    hs=contexto(p);puertas=[d for d in vanos(p)if d['tipo']=='puerta']
    # En grafo.escena.estructura el zócalo sobresale 23/2 mm de la cara de pared.
    margen=max(0,math.ceil(max(m['espesor'] for m in p['muros'])/2 + 23/2 + 4)-100)
    def pose(k,l,f,ajuste=0):
        amb=p['zonas'][CAT[k][-1]]
        # La profundidad de las mesas es ortogonal al eje que decide el modelo.
        retiro=round((amb[3 if l in 'NS'else 2]-CAT[k][1])/2-100) if k in ('centro','comedor')else margen
        if k=='escritorio':retiro=max(160,retiro)
        if k=='sofa':retiro=max(260,retiro)
        # El modelo usa el porcentaje del tramo físicamente disponible, incluidos sus dos extremos.
        recorrido=amb[2 if l in 'NS' else 3]-CAT[k][0]-200
        util=recorrido-2*margen
        fraccion=round((margen+f*util/100)*100/recorrido,6) if recorrido>0 else f
        z=colocar(amb,k,[l,fraccion,retiro+ajuste])
        z.update(util=f,ajuste=ajuste)
        return z
    def personal(z):
        k=z['id'];n=z['zona'];x,y,w,h=p['zonas'][n];a,b,c,d=z['caja']
        if min(a-x,b-y,x+w-a-c,y+h-b-d)<100+margen:return 'extremo sin margen de zócalo'
        error=fija(z,p['zonas'][n],hs[n])
        if error:return error
        for v in puertas:
            if hojas(v,{k:z['caja']}):return 'barrido '+v['id']
        return ''
    return hs,pose,personal,margen

def choque(z,esc):
    for q in esc.values():
        motivo=conflicto(z,q)or ('margen' if choque_real(z,q) else '')
        if motivo:return motivo+' con '+q['id']
    return ''

class Criterio:
    def __init__(self,p,g,reglas=None):
        self.p,self.g=p,g
        self.huecos,self.pose,self.fisico,self.margen=contrato(p,g)
        self.reglas=reglas or []
        self.banco={};self.consultas=0
    def personal(self,z):
        return self.fisico(z) or cr.individual(self.reglas,z,self.p,self.huecos)
    def bloqueo(self,z,esc):
        for vinculo in cr.pendientes_frente(self.reglas,z['id']):
            if vinculo in esc and not cr.frente(z,esc[vinculo]):return 'no queda frente a '+vinculo
        return choque(z,esc)
    def posible_par(self,z,esc):
        for vinculo in cr.pendientes_frente(self.reglas,z['id']):
            if vinculo not in esc and not any(not self.bloqueo(v,{**esc,z['id']:z})for v in self.dominio(vinculo)):return False
        return True
    def dominio(self,k):
        if k not in self.banco:
            opciones=[]
            for delta in ([0,180,-180,335,-335] if k in ('centro','comedor') else [0]):
                for f in [50,22,78,10,90,38,62,30,70,4,96,16,84,44,56,0,100]:
                    for l in 'NESO':
                        z=self.pose(k,l,f,delta)
                        if not self.personal(z):opciones.append(z)
            self.banco[k]=opciones
        return self.banco[k]
    def futuro(self,n,esc):
        """Test de existencia acotado. No entrega las poses de la búsqueda al modelo ni al resultado."""
        claves=[k for k,c in CAT.items()if c[-1]==n and k not in esc]
        if not claves:return True
        presentes={k:z for k,z in esc.items()if z['zona']==n}
        libres={k:[z for z in self.dominio(k) if not self.bloqueo(z,presentes)]for k in claves}
        limite=180
        def existe(pool,e):
            nonlocal limite
            if limite<=0:return False
            if not pool:
                limite-=1;self.consultas+=1
                if errores_ruta(self.p,e):return False
                return n!='cocina' or bool(comparar_kitchen(self.p,e,self.g))
            k=min(pool,key=lambda a:len(pool[a]))
            for z in pool[k]:
                if limite<=0:break
                nuevo={a:[v for v in opciones if not self.bloqueo(v,{k:z})]for a,opciones in pool.items()if a!=k}
                if all(nuevo.values()) and existe(nuevo,{**e,k:z}):return True
            return False
        return existe(libres,presentes)
    def veto(self,z,estado):
        k=z['id'];n=z['zona']
        error=self.personal(z) or self.bloqueo(z,estado)
        if error:return error
        union={**estado,k:z}
        mal=errores_ruta(self.p,union)
        if mal:return 'sin acceso a '+', '.join(mal)
        if not self.futuro(n,union):return 'sin continuación verificada para los pendientes'
        cocina={a:v for a,v in union.items()if v['zona']=='cocina'}
        if len(cocina)==sum(a[-1]=='cocina'for a in CAT.values()):
            mod=comparar_kitchen(self.p,cocina,self.g)
            if not mod:return 'faltan integrados o ruta de cocina'
            if n=='cocina':
                from grafo.verificacion import navegacion
                r=navegacion(self.p,union,300,obstaculos=[q['caja'] for q in mod['tramos'] if not q['superior']],recogidas=True)
                if not all(r['ambientes'].values())or not all(r['servicio'].values()):return 'ruta obstruida por encimera'
        return ''
    def rescate(self,k,estado,omitidos,semilla,maximo=5):
        # Muestra sin ordenar por calidad. La posición inicial del menú no codifica la puntuación.
        opciones={};vistos=set()
        for j in range(2):
            for z in barajar(self.dominio(k),semilla+j):
                l=z['propuesta'][0];codigo=l+str(z['util'])+(f"{z['ajuste']:+d}"if z['ajuste']else '')
                if codigo in omitidos or codigo in opciones or (j==0 and l in vistos):continue
                if not self.veto(z,estado):
                    opciones[codigo]=z;vistos.add(l)
                    if len(opciones)>=maximo:break
            if len(opciones)>=maximo:break
        return {q:opciones[q] for q in barajar(opciones,semilla+11)}

def mostrar_posicion(z):
    a,_,c=z['propuesta'];b=z['util']
    return f"{z['id']} {a}{b}% retiro {c} mm"

def pregunta(meta,k,pendientes,motor,estado,anterior):
    n=CAT[k][-1];amb=motor.p['zonas'][n];datos=CAT[k]
    locales=[mostrar_posicion(z) for z in estado.values()if z['zona']==n]
    return (f'Meta del cliente: {meta}\nYa colocados {len(estado)} de {len(CAT)}. {anterior}\n'
        f'Ahora solo {k}, ancho {datos[0]}, fondo {datos[1]}, alto {datos[2]} mm. {NOMBRES[n]} de {amb[2]} x {amb[3]} mm.\n'
        'Huecos en mm: '+', '.join(datos_huecos(amb,motor.huecos[n]))+'.\n'
        'En esta habitación: '+(', '.join(locales) or 'todavía vacía')+'.\n'
        'Pared de apoyo: N norte, S sur, E este, O oeste. Porcentaje útil 0 a 100, 50 es el centro, 25 y 75 son los cuartos. Eje horizontal de izquierda a derecha en N/S y vertical de arriba abajo en E/O. '
        'Elegí una posición que cumpla la meta, lejos de los pasos y otras piezas. El programa fija el retiro. '
        'Elegí también la próxima pieza pendiente: '+', '.join(pendientes)+'.')

def dominio_local(k,motor,estado,semilla,omitidas):
    """Solo elimina choques inmediatos. Se conservan las coordenadas sin puntuación de diseño."""
    opciones={}
    for z in motor.dominio(k):
        if z['ajuste'] or motor.bloqueo(z,estado) or not motor.posible_par(z,estado):continue
        c=z['propuesta'][0]+str(z['util'])
        if c not in omitidas:opciones[c]=z
    return {c:opciones[c] for c in barajar(opciones,semilla)}

def paso_breve(meta,k,pendientes,motor,estado,oferta,causa):
    """Lectura local, sin escoger por el cliente. No recibe los planos resueltos de otras pruebas."""
    n=CAT[k][-1];amb=motor.p['zonas'][n]
    elementos=[mostrar_posicion(z)for z in estado.values() if z['zona']==n]
    medidas=', '.join(datos_huecos(amb,motor.huecos[n]))
    return (f'Pedido: {meta}\nUbicá solo {k} en {NOMBRES[n]} {amb[2]}×{amb[3]} mm. Ya puestos aquí: '+(', '.join(elementos)or 'ninguno')+
            '.\n'+medidas+'.\n'+(causa+'. ' if causa else '')+
            'p = pared y porcentaje útil (N/S desde izquierda, E/O desde arriba, + o - indica ajuste mm). Elegí lo que más cumpla el pedido: '+
            ' '.join(oferta)+'.\ns = próxima pieza que vos decidas: '+', '.join(pendientes)+'.')

def entregar(s,p,estado,g,doc,prueba,info,historial):
    out=s.out
    if not prueba['aprobado']:raise ValueError('No se exporta una distribución con conflictos pendientes.')
    resumen(p,estado,tramos=doc['complementos'],ancho=950).save(out/'planta-final.png')
    guardar(out/'descomposicion.json',dict(orden=leer(out/'estado.json')['orden'],pasos=[{k:q[k] for k in ('grupo','corte','aceptado','codigo','autor')} for q in historial]))
    guardar(out/'decision.json',dict(distribucion={k:v['propuesta']for k,v in estado.items()},enfoque='por turnos'))
    guardar(out/'escena.json',doc);dibujar(p,out/'planta.svg',estado)
    s.evento('Construir y releer el modelo',piezas=len(doc['piezas']))
    glb=out/'modelo.glb';mesh=empaquetar(doc,glb,True)
    agenda=getattr(s,'agenda',None)
    if agenda:agenda.confirmar('exportar',huella=mesh['huella'])
    grupos=set();tri=0
    for node,coords,norm,tex,indices in leer_glb(glb):
        grupos.add(node['grupo']);tri+=len(indices)
    if not set(CAT)<=grupos or tri!=mesh['triangulos'] or firma(glb)!=mesh['huella']:raise ValueError('Malla incompleta')
    seg=s.tiempo();vigentes=[a for a in historial if a['aceptado']and not a.get('retirado')]
    if len(vigentes)!=len(CAT) or any(estado[a['grupo'][0]]['propuesta']!=a['pose']for a in vigentes):raise ValueError('Traza de posiciones incompleta')
    res=dict(estado='verificado' if time.monotonic()<=s.fin else 'fuera de plazo',consultas=s.n,total_s=seg,modelo=mesh,piezas=len(doc['piezas']),
        integrados=prueba['integrados'],zonas=len(p['zonas']),huecos=sum(info['vanos'].values()),muebles=len(estado),
        decisiones_qwen=sum(a['autor']==M for a in vigentes),forzadas=sum(a['autor']=='restricciones'for a in vigentes),
        libres=sum(a['corte']=='libre'for a in vigentes),asistidas=sum(a['corte']=='rescate'for a in vigentes),
        coordenadas=sum(a['corte']=='coordenadas'for a in vigentes),
        rechazos=sum(not a['aceptado']for a in historial),primera=sum(a['autor']=='primera admisible'for a in vigentes),
        detalle_visual={},condiciones=prueba.get('condiciones_pedido',[]),respuesta='Casa completa por turnos. Se controlaron '+str(len(prueba.get('condiciones_pedido',[])))+' condiciones reconocidas en el texto. Verificá las propuestas y los ajustes en el registro.',
        alcance='Catálogo fijo por habitación. La orientación y la posición longitudinal se deciden por turno. El motor fija el retiro. Sin certificación de mecanismos ni instalaciones.')
    if agenda:
        agenda.confirmar('comprobar',triangulos=tri)
        res.update(perfil='pomodoro',cambios=sum(t['cambio']for t in s.estrategias),
            revisiones=len(s.revisiones),acabados=leer(out/'acabados.json')['seleccion'],
            respuesta=f"Qwen completó {len(estado)} grupos, {len(s.revisiones)} revisiones de bloque y ocho acabados. El motor verificó el archivo 3D.")
    if hasattr(s,'registrar_grafo'):
        res.update(perfil='grafo',variante=s.ficha['variante'])
        s.registrar_grafo(entrega=dict(estado=res['estado'],grupos=len(estado),modelo=mesh['huella']))
        res.update(total_s=s.tiempo(),estado='verificado' if time.monotonic()<=s.fin else 'fuera de plazo')
    guardar(out/'resultado.json',res)
    s.evento('Terminado',segundos=seg,estado=res['estado'])
    if res['estado']!='verificado':raise TimeoutError('Ejecución fuera de plazo')
    return res

def ejecutar(destino,encargo,inicio,fin,adjunto=None,*,sesion=Sesion,control=False,orden_fijo=None,coordenadas=True,leer_relaciones=True):
    archivo=Path(adjunto) if adjunto else FUENTE/'plano-vacio.png'
    if not encargo.strip() or len(encargo)>670:raise ValueError('Escribí una meta de 1 a 670 caracteres.')
    with sesion(destino,encargo,inicio,fin,'turnos',2048)as s:
        if sha(FUENTE/'muebles.png')!=leer(FUENTE/'ficha-lamina.json')['archivo']or sorted(v['medida']for v in leer(FUENTE/'ficha-lamina.json')['dibujos'])!=sorted(z[:3]for z in CAT.values()):raise ValueError('Catálogo incoherente.')
        s.ficha.update(coordenadas=coordenadas,leer_relaciones=leer_relaciones,politica='primera admisible sin modelo' if control else ('Qwen elige la próxima pieza y una coordenada físicamente posible a nivel local, sin ordenar por nota.' if coordenadas else 'Qwen elige el orden, la pared y el porcentaje. Solo tras rechazo recibe posiciones válidas.'),
            planta=sha(archivo),lamina=sha(FUENTE/'muebles.png'),catalogo=sha(FUENTE/'ficha-lamina.json'),grafo=INICIAL,turnos=sha(Path(__file__)),
            fuentes={k.name:sha(k)for k in (LIB/'grafo').glob('*.py')})
        guardar(destino/'encargo.json',s.ficha)
        s.evento('Medir la planta sin muebles')
        p,info=leer_png(archivo);guardar(destino/'plano-detectado.json',p);guardar(destino/'lectura.json',info)
        g=inicial()
        if firma(g)!=INICIAL:raise ValueError('Grafo maestro modificado')
        reglas=cr.extraer(encargo,CAT)if leer_relaciones else []
        motor=getattr(s,'criterio',Criterio)(p,g,reglas)
        guardar(destino/'condiciones.json',dict(fuente='Reglas literales de Python sobre el pedido. La selección entre posiciones admisibles se registra aparte.',condiciones=reglas))
        if reglas:s.evento('Comprobar condiciones del pedido',condiciones=len(reglas))
        estado={};hist=[];orden=[];descartes={k:set()for k in CAT}
        guardar(destino/'reglas.json',dict(retiro_extra_mm=motor.margen,retiro_escritorio_minimo_mm=160,retiro_sofa_minimo_mm=260,porcentaje='0 a 100 del tramo útil después del margen en ambos extremos. pose[1] expresa la conversión al eje del motor.',
            retiro_mesas='centrado perpendicular al eje elegido',reintentos='Coordenadas locales sin puntuar y, si hace falta, opciones con continuidad comprobada.'if coordenadas else 'Propuesta libre, luego hasta tres consultas de reparación con alternativas viables sin ordenar por nota.',
            semilla_orden=8241,agenda='fijada para comparación'if orden_fijo else 'barajada' if control else 'modelo'))
        def registrar():
            guardar(destino/'estado.json',dict(meta=encargo,propuestas={k:v['propuesta']for k,v in estado.items()},faltan=[k for k in CAT if k not in estado],
                orden=orden,historial=hist,pruebas_de_continuidad=motor.consultas))
            if getattr(s,'agenda',None):
                s.agenda.actualizar(estado,hist)
                s.guardar_avance(p,estado)
                if hasattr(s,'actualizar_estado'):s.actualizar_estado(estado,hist)
        def pendientes(sin=''):
            if orden_fijo:return [k for k in orden_fijo if k not in estado and k!=sin]
            opciones=barajar([k for k in CAT if k not in estado and k!=sin],8241+len(estado))
            if getattr(s,'agenda',None):
                opciones=s.agenda.listas(opciones,estado,sin)
                if not opciones and len(estado)+bool(sin)<len(CAT):raise ValueError('Grafo sin tareas habilitadas')
            return opciones
        registrar();lista=pendientes()
        if control:actual=lista[0]
        elif hasattr(s,'iniciar_grafo'):
            actual=s.iniciar_grafo(motor,lista)
            g=motor.g
        else:
            solicitud=f'Meta: {encargo}\nDividí la tarea. Elegí la primera pieza que convenga fijar, solo una. El resto lo decidirás tras cada paso. Pendientes: '+', '.join(lista)
            actual=s.pedir('inicio',solicitud,obj(primero=enum(lista)),salida=32)['primero']
        aviso='Planta leída.';revision=0
        while True:
            while len(estado)<len(CAT):
                if time.monotonic()>=fin:raise TimeoutError('Fin del presupuesto de tiempo')
                k=actual;assert k not in estado and k in CAT
                if getattr(s,'agenda',None):
                    if k not in pendientes():raise ValueError('Tarea fuera de orden en el grafo')
                    s.preparar_paso(motor,estado,k,aviso)
                n=CAT[k][-1];pend=pendientes(k)or['fin'];orden.append(k)
                pregunta_base=pregunta(encargo,k,pend,motor,estado,aviso)
                # En modo libre no ve una lista en el primer intento. En modo de coordenadas ve todas las posiciones locales de la malla de muestreo.
                motivo='';continuar=None
                for vuelta in range(4):
                    if time.monotonic()>=fin:raise TimeoutError('Fin del presupuesto de tiempo')
                    semilla=7107+list(CAT).index(k)*71+vuelta*19+revision*1151
                    ofertas={};autor=M;datos=None
                    libre=not coordenadas and not control and not vuelta and not descartes[k]
                    local=False
                    try:
                        if coordenadas and not vuelta and not descartes[k]:
                            ofertas=dominio_local(k,motor,estado,semilla,descartes[k])
                            local=bool(ofertas)
                        if local:
                            if hasattr(s,'ofrecer'):ofertas=s.ofrecer(motor,k,ofertas,estado,False)
                            if control:
                                codigo=next(iter(ofertas));proximo=pend[0];autor='primera admisible'
                            elif hasattr(s,'elegir_paso'):
                                datos=s.elegir_paso(k,pend,motor,estado,ofertas,motivo)
                                codigo=datos['p'];proximo=datos['s']
                            else:
                                msg=paso_breve(encargo,k,pend,motor,estado,ofertas,motivo)
                                datos=s.pedir(k,msg,obj(p=enum(ofertas),s=enum(pend)),salida=48)
                                codigo=datos['p'];proximo=datos['s']
                            if len(ofertas)==1:autor='restricciones'
                            z=ofertas[codigo]
                        elif libre:
                            datos=s.pedir(k,pregunta_base,obj(pared=enum(barajar('NESO',semilla)),porcentaje=entero(0,100),siguiente=enum(pend)),salida=64)
                            z=motor.pose(k,datos['pared'],datos['porcentaje']);codigo=datos['pared']+str(datos['porcentaje'])
                            proximo=datos['siguiente']
                        else:
                            ofertas=motor.rescate(k,estado,descartes[k],semilla if (coordenadas or not control) else semilla+19)
                            if not ofertas:raise ValueError('No se encontró opción viable en el muestreo de '+k)
                            if hasattr(s,'ofrecer'):ofertas=s.ofrecer(motor,k,ofertas,estado,True)
                            if control:
                                codigo=next(iter(ofertas));proximo=pend[0];autor='primera admisible'
                            elif hasattr(s,'consultar_punto'):
                                datos=s.consultar_punto(k,pend,motor,estado,ofertas,motivo or aviso,ajuste=True)
                                codigo=datos['p'];proximo=datos['s']
                            else:
                                msg=pregunta_base+f'\nCorrección: {motivo or aviso}. Elegí una posición exacta entre las permitidas (pared, porcentaje útil y si figura, ajuste de fondo en mm): '+', '.join(ofertas)
                                datos=s.pedir(k+'-ajuste',msg,obj(posicion=enum(ofertas),siguiente=enum(pend)),salida=64)
                                codigo=datos['posicion'];proximo=datos['siguiente']
                            if len(ofertas)==1:autor='restricciones'
                            z=ofertas[codigo]
                    except Rechazo as exc:
                        motivo=str(exc);s.evento('Respuesta inválida',pieza=k,causa=motivo)
                        hist.append(dict(zona=n,autor=autor,grupo=[k],codigo='incompleta',aceptado=False,corte='formato',motivo=motivo,consulta=s.n))
                        registrar();continue
                    motivo=motor.veto(z,estado)
                    veredicto=motivo
                    if not motivo and datos and datos.get('v')=='cambiar':
                        motivo='Qwen pidió revisar la posición'
                    reg=dict(zona=n,grupo=[k],autor=autor,codigo=codigo,aceptado=not motivo,corte='coordenadas' if local else 'libre' if libre else 'control' if control else 'rescate',
                        consulta=None if control else s.n,pose=z['propuesta'],porcentaje_util=z['util'],centro_mm=z['centro'],oferta=list(ofertas),siguiente=proximo,
                        posibles_siguientes=pend,instante=s.tiempo(),motivo=motivo,antes={j:v['propuesta']for j,v in estado.items()})
                    if getattr(s,'agenda',None):
                        reg.update(control_motor=veredicto or 'aprobado',revision_qwen=datos['v'] if datos['opcional'] else 'sin alternativa',
                                   estrategia=s.modo,contexto=s.contexto)
                    hist.append(reg)
                    if motivo:
                        descartes[k].add(codigo);motivo=codigo+' inválida por '+motivo
                        s.evento('Posición rechazada',pieza=k,motivo=motivo);registrar();continue
                    estado[k]=z;continuar=proximo;aviso='Último control aceptado: '+mostrar_posicion(z)+'.'
                    s.evento('Posición aceptada',pieza=k,posicion=codigo,fuente=reg['corte'],pendientes=len(CAT)-len(estado))
                    registrar();break
                if continuar is None:raise ValueError('No se completó la pieza '+k)
                actual=continuar
                if getattr(s,'agenda',None):
                    reabrir=s.revisar_bloque(motor,estado,hist,k)
                    if reabrir:
                        ult=next(a for a in reversed(hist) if a['grupo']==[reabrir] and a['aceptado'] and not a.get('retirado'))
                        ult['retirado']='revision-qwen-'+str(s.n)
                        descartes[reabrir].add(ult['codigo']);estado.pop(reabrir)
                        actual=reabrir;aviso=f'Pediste revisar {actual}. Evitá {ult["codigo"]}.'
                        registrar()
            revision+=1;s.evento('Auditar componentes, puertas y accesos',revision=revision)
            estado={k:estado[k]for k in CAT}
            doc,prueba=revisar(p,estado,g)
            prueba['condiciones_pedido']=cr.evaluar(reglas,estado,p,motor.huecos)
            if not all(x['cumple']for x in prueba['condiciones_pedido']):prueba['aprobado']=False
            guardar(destino/f'control-{revision}.json',prueba);guardar(destino/'auditoria.json',prueba)
            if prueba['aprobado']:
                if getattr(s,'agenda',None):s.acabados(doc)
                return entregar(s,p,estado,g,doc,prueba,info,hist)
            if revision>=5:raise ValueError('Persisten conflictos en las envolventes. Revisá auditoria.json.')
            fallos=prueba['detalle']['riesgos']+prueba['detalle']['riesgos_de_giro']+prueba['programa']['incidencias']
            afectados=[]
            for fallo in fallos:
                afectados.extend(a for a in [*fallo.get('par','').split(' · '),fallo.get('id'),fallo.get('mueble')] if a in estado)
            afectados.extend(a for a in prueba['sin_ruta']if a in estado)
            if not afectados:raise ValueError('El verificador no aisló el conflicto. Revisá auditoria.json.')
            actual=afectados[0];ult=next(a for a in reversed(hist)if a['grupo']==[actual] and a['aceptado']and not a.get('retirado'))
            ult['retirado']=revision;descartes[actual].add(ult['codigo']);estado.pop(actual)
            aviso=f"Se reabre solo {actual} después de la revisión 3D. Evitá {ult['codigo']}."
            s.evento('Revisión local',pieza=actual,revision=revision);registrar()

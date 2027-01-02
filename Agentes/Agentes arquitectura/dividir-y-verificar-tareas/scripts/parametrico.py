"""Grafo de diseño local. La dirección elige prioridades. Los nodos hijos heredan datos,
no soluciones. Las reglas de factibilidad y el patrón de la biblioteca se conservan."""
import json,time,statistics
from pathlib import Path
from graphlib import TopologicalSorter
from local2b import guardar, enum, obj, M
from por_turnos import CAT,NOMBRES,Criterio,comparar_kitchen
from pomodoro import Pomodoro
from grafo_tareas import SALAS,agrupar,LOTES
from grafo.versiones import actualizar,validar,INICIAL,parametros
from grafo.distribucion import evidencia
from grafo.verificacion import navegacion,huella_en_reposo
from grafo import firma
from acabados_qwen import opciones as acabados

# Pesos de preferencia. Una puntuación nunca invalida un veto del motor.
CAMPOS=('paso','ventana','alineacion','servicio','privacidad')
PERFILES={
 'equilibrio':(2,2,2,2,2),
 'circulación':(7,1,1,4,1),
 'luz natural':(2,7,2,1,1),
 'privacidad':(2,1,2,1,7),
 'alineación':(2,2,6,3,1),
}
AMBIENTES={
 'día':dict(hora=11,temperatura=4000,lux=400),
 'tarde':dict(hora=17,temperatura=3200,lux=350),
 'noche':dict(hora=21,temperatura=2700,lux=250),
}
# Las familias seleccionan perfiles enteros del catálogo con sus mapas físicos.
PALETAS={
 'libre':{k:list(v) for k,v in acabados.items()},
 'madera cálida':dict(frentes=['teca vertical','nogal','roble'],tiradores=['latón','latón envejecido'],
    encimera=['calacatta oro','granito claro'],azulejos=['esmalte satinado','azulejo salvia'],
    piso=['roble','nogal','madera clara'],sofa=['tejido terracota','tejido arena','cuero café'],
    mesa=['teca','roble','nogal'],manta=['terracota','tabaco','lino claro']),
 'clara':dict(frentes=['laca blanca mate','laca greige'],tiradores=['inox cepillado','latón'],
    encimera=['cuarzo blanco','granito claro','calacatta oro'],azulejos=['esmalte satinado','cuarzo blanco'],
    piso=['madera clara','porcelanato madera'],sofa=['tejido lino','tejido arena','tejido salvia'],
    mesa=['madera clara','roble'],manta=['lino claro','verde salvia']),
 'contraste':dict(frentes=['nogal','laca blanca mate'],tiradores=['negro satinado','inox cepillado'],
    encimera=['granito negro','cuarzo blanco'],azulejos=['azulejo salvia','cuarzo blanco'],
    piso=['concreto pulido','nogal'],sofa=['cuero café','tejido salvia','tejido terracota'],
    mesa=['nogal','madera clara'],manta=['verde salvia','tabaco'])
}
CAMPOS_RAIZ=dict(prioridad=list(PERFILES),paleta=list(PALETAS),luz=list(AMBIENTES),
                  foco=list(SALAS),reserva=['60','90','120'])
def validar_consigna(d):
    if not isinstance(d,dict) or not set(d)<=(set(CAMPOS_RAIZ)|{'influencia','zonas'}):
        raise ValueError('Parámetros desconocidos. Usá el JSON de parámetros exportado por el grafo.')
    f={}
    for k,lista in CAMPOS_RAIZ.items():
        if k not in d:continue
        v=str(d[k])
        if v not in lista:raise ValueError('Valor de '+k+' no admitido.')
        f[k]=v
    w=d.get('influencia',65)
    if type(w)!=int or not 0<=w<=100:raise ValueError('Influencia global fuera de 0 a 100.')
    zonas=d.get('zonas',{})
    if not isinstance(zonas,dict) or not set(zonas)<=set(SALAS) or not all(type(v)==str and v in PERFILES for v in zonas.values()):
        raise ValueError('Revisá los objetivos de cada ambiente.')
    return f,w,dict(zonas)

def combinar(a,b,porcentaje):
    return {k:round((x*porcentaje+y*(100-porcentaje))/100,5)
            for k,x,y in zip(CAMPOS,PERFILES[a],PERFILES[b],strict=True)}
def evaluar(datos,pesos):
    return round(sum(datos[k]*pesos[k]for k in CAMPOS)/sum(pesos.values()),7)
def reparto(faltan,foco,saldo,reserva):
    tiempo=max(0.,saldo-float(reserva))
    costo={k:1.6 if CAT[k][-1]==foco else 1. for k in faltan}
    suma=sum(costo.values())
    return {k:round(tiempo*v/suma,3)for k,v in costo.items()}
def acortar(xs,lim):
    # El motor no completa el menú con una solución previa. Mantener todas las direcciones cuando quepan.
    mapa={}
    for x in xs:mapa.setdefault(x['codigo'][0],x)
    conservar={x['codigo'] for x in list(mapa.values())[:lim]}
    for x in xs:
        if len(conservar)>=lim:break
        conservar.add(x['codigo'])
    return [x['codigo'] for x in xs if x['codigo'] in conservar]

def publicar_grafo(destino,doc):
    guardar(destino/'grafo-parametrico.json',doc)
    base=(Path(__file__).resolve().parents[1]/'assets/grafo-parametrico.html').read_text('utf8')
    if base.count('@@GRAFO@@')!=1:raise RuntimeError('Plantilla de grafo incorrecta')
    datos=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    salida=destino/'grafo.html'
    tmp=destino/'grafo.actualizando'
    tmp.write_text(base.replace('@@GRAFO@@',datos.replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')),'utf8')
    tmp.replace(salida)
class CriterioGrafo(Criterio):
    """Protege también los accesos que la fase de integrados exige con sillas fuera."""
    def veto(self,z,estado):
        motivo=super().veto(z,estado)
        if motivo:return motivo
        activos={**estado,z['id']:z}
        if not any(list(huella_en_reposo(q))!=list(q['caja'])for q in activos.values()):return ''
        cocina=[k for k,v in CAT.items() if v[-1]=='cocina']
        paso=navegacion(self.p,activos,300,recogidas=False)
        perdidos=[k for k in cocina if k in activos and not paso['servicio'][k]]
        if not paso['ambientes']['cocina'] or perdidos:
            return 'paso para los integrados con sillas desplegadas: '+(', '.join(perdidos) or 'cocina')
        if set(cocina)<=activos.keys() and not comparar_kitchen(self.p,activos,self.g):
            return 'los integrados pierden su acceso o su superficie con la casa completa'
        return ''

class Parametrico(Pomodoro):
    criterio=CriterioGrafo
    def __init__(self,*a,ajustes=None,**kw):
        self.fijados,self.influencia,self.locales=validar_consigna({} if ajustes is None else ajustes)
        super().__init__(*a,**kw)
        self.raiz={};self.lugares={};self.ensayos=[];self.ultimo={}
        self.ficha.update(perfil='grafo',estrategia='Dirección de la vivienda, plan de ambientes, tareas por pieza y auditoría de Pomodoro.')
        self.asignado=0
        self.estimado=0
        self.salidas={}
        self.sonda={}
    def pedir(self,nombre,pregunta,*args,**kw):
        if nombre=='planificar':
            pregunta+=f"\nCriterio global: {self.raiz['prioridad']}. Mayor atención a {NOMBRES[self.raiz['foco']]}. Elegí el ancla que condiciona a las demás."
        elif nombre=='estrategia':
            pregunta+=f"\nReservá {self.raiz['reserva']} s para cerrar. Orientación por pieza actual: {self.asignado:.1f} s. Si queda poco saldo, evitá pasos opcionales."
        elif nombre.startswith('materiales-'):
            pregunta+=f"\nPaleta de la casa: {self.raiz['paleta']}. Luz de {self.raiz['luz']}. Respetá las selecciones previas."
        return super().pedir(nombre,pregunta,*args,**kw)
    def iniciar_grafo(self,motor,orden):
        from grafo_tareas import planificar
        self.plano=motor.p;self.guardar_avance(motor.p,{})
        self.evento('Dirección · prioridades, ambiente focal y reserva de tiempo')
        faltan={k:v for k,v in CAMPOS_RAIZ.items()if k not in self.fijados}
        iniciales=self.fijados.copy()
        self.consulta_raiz=None
        if faltan:
            campos='\n'.join(k+' = '+', '.join(v) for k,v in faltan.items())
            msg=(f'Pedido: {self.meta}\nDefiní la dirección global de la vivienda. Decidí solo los campos abiertos. '
                 'Prioridad espacial, paleta, momento de luz, foco (ambiente al que dedicar más tiempo) y reserva de segundos para auditar y exportar.\n'
                 'Fijos del usuario: '+(str(self.fijados)if self.fijados else 'ninguno')+'\n'+campos)
            iniciales.update(self.pedir('direccion',msg,obj(**{k:enum(v)for k,v in faltan.items()}),salida=94))
            self.consulta_raiz=self.n
        self.raiz=iniciales
        self.evento('Dirección fijada',**self.raiz)
        w=combinar(self.raiz['prioridad'],'equilibrio',100)
        pesos=parametros(motor.g)['geometria']['pesos']
        self.modelo_parametrico=actualizar(motor.g,dict(geometria=dict(pesos={**pesos,**w}),
                                           luz=AMBIENTES[self.raiz['luz']]))
        validar(self.modelo_parametrico)
        if firma(motor.g)!=INICIAL:raise RuntimeError('El patrón dejó de coincidir.')
        motor.g=self.modelo_parametrico
        guardar(self.out/'variante.json',motor.g)
        self.ficha.update(variante=firma(motor.g),valores_usuario={**self.fijados,'zonas':self.locales},
          politica='Qwen elige los campos abiertos de la dirección y los objetivos locales. El motor ordena y acota las posiciones según afinidad y tiempo. Qwen elige una y decide la próxima tarea habilitada.',
          influencia=self.influencia)
        from local2b import leer
        reglas=leer(self.out/'reglas.json')
        reglas.update(reintentos='Menú ordenado por preferencias y limitado según el tiempo por tarea. Si se rechaza una posición se buscan alternativas verificadas.',
                      criterios=CAMPOS,perfil=self.raiz['prioridad'],agenda='Qwen, con anclas y dependencias verificadas',influencia=self.influencia)
        guardar(self.out/'reglas.json',reglas)
        guardar(self.out/'encargo.json',self.ficha)
        self.agenda=planificar(self,motor,orden)
        grupos=agrupar(orden)
        salas=[n for n in SALAS if n not in self.locales]
        q={}
        if salas:
            filas=[]
            for n in salas:
                dim=motor.p['zonas'][n]
                v=sum(g['tipo']=='ventana'for g in motor.huecos[n])
                filas.append(f"{n}: {dim[2]}×{dim[3]} mm, {v} ventanas. Primero {self.agenda.eleccion[n]}, luego "+', '.join(k for k in grupos[n]if k!=self.agenda.eleccion[n]))
            msg=(f"Pedido: {self.meta}\nObjetivo de casa: {self.raiz['prioridad']}. "
                 "Antes de ubicar los muebles, fijá para cada ambiente un criterio espacial local. Opciones: "+
                 ', '.join(PERFILES)+'.\n'+'\n'.join(filas))
            q=self.pedir('ambientes',msg,obj(**{k:enum(PERFILES)for k in salas}),salida=116)
        self.lugares={k:dict(criterio=v,origen='usuario'if k in self.locales else M,
                consulta=None if k in self.locales else self.n,primero=self.agenda.eleccion[k],
                pesos=combinar(self.raiz['prioridad'],v,self.influencia))for k,v in {**self.locales,**q}.items()}
        self.receta={**self.raiz,'zonas':{k:v['criterio']for k,v in self.lugares.items()},'influencia':self.influencia}
        guardar(self.out/'parametros.json',self.receta)
        self.inicial=reparto(CAT,self.raiz['foco'],self.fin-time.monotonic(),self.raiz['reserva'])
        self.evento('Organigrama preparado',ambientes=len(self.lugares),grupos=len(CAT))
        self.registrar_grafo()
        return self.agenda.primero

    def preparar_paso(self,motor,estado,k,aviso):
        saldo=self.fin-time.monotonic()
        self.restante=reparto([n for n in CAT if n not in estado],self.raiz['foco'],saldo,self.raiz['reserva'])
        self.asignado=self.restante[k]
        self.estimado=statistics.mean(self.duraciones[-6:]or[12.])
        super().preparar_paso(motor,estado,k,aviso)
        self.evento('Tarea individual',zona=CAT[k][-1],pieza=k,sugerencia_s=round(self.asignado,1))
    def contexto_paso(self,k,estado,motor):
        local=self.lugares[CAT[k][-1]]
        return (f"Casa: {self.raiz['prioridad']}. Ambiente: {local['criterio']}. Ancla: {local['primero']}. "
                f"Tiempo orientativo para {k}: {self.asignado:.0f} s. Los puntos están ordenados por afinidad. "+
                super().contexto_paso(k,estado,motor))
    def ofrecer(self,motor,k,oferta,estado,ajuste):
        zona=CAT[k][-1];local=self.lugares[zona]
        vals=[]
        for orden,(codigo,z)in enumerate(oferta.items()):
            # No se mide fidelidad. El evaluador hereda únicamente los cinco criterios públicos.
            ev=evidencia(z,motor.p['zonas'][zona],motor.huecos[zona],z)
            datos={i:round(float(ev[i]),6)for i in CAMPOS}
            vals.append(dict(codigo=codigo,orden=orden,criterios=datos,afinidad=evaluar(datos,local['pesos']),
                             caja=z['caja'],pared=z['propuesta'][0],centro=z['centro']))
        vals.sort(key=lambda x:-x['afinidad'])
        margen=self.asignado/max(.01,self.estimado)
        limite=5 if margen<1.05 else 8 if margen<1.65 else 12
        menu=acortar(vals,limite)
        self.ensayos.append(dict(pieza=k,ambiente=zona,consulta=self.n+1,inicio_s=self.tiempo(),
            asignado_s=self.asignado,prevision_s=round(self.estimado,3),saldo_s=round(max(0.,self.fin-time.monotonic()),2),
            alternativas=vals,menu=menu,limite=limite,ajuste=ajuste))
        return {c:oferta[c] for c in menu}

    def consultar_punto(self,k,pend,motor,estado,oferta,motivo,ajuste=False):
        registro=self.ensayos[-1]
        assert registro['pieza']==k and registro['menu']==list(oferta)
        try:
            d=super().consultar_punto(k,pend,motor,estado,oferta,motivo,ajuste)
            registro.update(eleccion=d['p'],siguiente=d['s'],revision=d['v'])
            return d
        finally:
            registro.update(fin_consulta=self.n,duracion_s=round(self.tiempo()-registro['inicio_s'],3))
    def filtrar_materiales(self,clave,items):
        return [x for x in items if x in PALETAS[self.raiz['paleta']][clave]]

    def actualizar_estado(self,estado,historial):
        self.ultimo={k:v['propuesta'] for k,v in estado.items()}
        for z in self.ensayos[-2:]:
            t=next((a for a in reversed(historial) if a['consulta']==z.get('fin_consulta') and a['grupo']==[z['pieza']]),None)
            if t:
                z['resultado']=t['motivo'] or 'admitida'
                z['corte']=t['corte']
        self.registrar_grafo()
    def revisar_bloque(self,*args):
        pos=len(self.revisiones)
        try:return super().revisar_bloque(*args)
        finally:
            if pos!=len(self.revisiones):self.registrar_grafo()
    def acabados(self,doc):
        self.sonda={k:v['sonda'] for k,v in doc['luz']['interiores'].items()}
        super().acabados(doc)
        self.salidas=doc['seleccion_qwen']['seleccion']
        self.registrar_grafo()
    def registrar_grafo(self,entrega=None):
        # Las conexiones se construyen con las decisiones de la sesión. Los cambios de
        # posición quedan en eventos, no se crean aristas de vuelta al nodo padre.
        nodos={}
        def crear(k,tipo,requiere,estado,**extra):
            if k in nodos:raise ValueError('Nodo duplicado')
            nodos[k]=dict(tipo=tipo,requiere=list(requiere),estado=estado,**extra)
        crear('direccion','intencion',[],'verificado',valores=self.raiz,
              origen={k:'usuario' if k in self.fijados else M for k in self.raiz},
              consulta=self.consulta_raiz)
        crear('plano','planta',[],'verificado',sha256=self.ficha['planta'])
        crear('tiempo','reparto',['direccion'],'verificado',reserva_s=int(self.raiz['reserva']),asignacion_s=self.inicial)
        crear('paleta','familia',['direccion'],'verificado',oferta=PALETAS[self.raiz['paleta']])
        crear('luz','iluminacion',['direccion','plano'],'verificado',parametros=AMBIENTES[self.raiz['luz']],sondas=self.sonda)
        for zona,info in self.lugares.items():
            crear('zona/'+zona,'ambiente',['direccion','plano','tiempo'],'verificado',nombre=NOMBRES[zona],**info)
        for k,cat in CAT.items():
            item=self.agenda.etapas[k];pred=['zona/'+cat[-1]]+['pieza/'+i for i in item['requiere'] if i!='plano']
            crear('pieza/'+k,'mueble',pred,item['estado'],zona=cat[-1],medida_mm=cat[:3],
                  consulta=item.get('consulta'),codigo=item.get('codigo'),pose=self.ultimo.get(k),
                  duracion_s=round(sum(z.get('duracion_s',0)for z in self.ensayos if z['pieza']==k),3))
        crear('auditoria','comprobacion',['pieza/'+k for k in CAT],self.agenda.etapas['auditoria']['estado'])
        deps=['auditoria','paleta','luz']
        for i,par in enumerate(LOTES,1):
            step=self.agenda.etapas['materiales-'+str(i)]
            for nombre in par:
                crear('acabado/'+nombre,'superficie',deps,step['estado'],seleccion=self.salidas.get(nombre),consulta=step.get('consulta'))
            deps=['acabado/'+nombre for nombre in par]+['paleta','luz']
        crear('modelo','entrega',['acabado/'+k for k in acabados]+['auditoria','luz'],self.agenda.etapas['comprobar']['estado'])
        aristas={k:v['requiere'] for k,v in nodos.items()}
        if any(not set(v)<=nodos.keys() for v in aristas.values()):raise ValueError('Dependencia desconocida')
        orden=list(TopologicalSorter(aristas).static_order())
        datos=dict(formato='organigrama-vivienda/1',meta=self.meta,modelo=M,plano=self.plano,version=self.ficha['variante'],
            referencia=INICIAL,perfiles=PERFILES,criterios=CAMPOS,materiales=PALETAS,luces=AMBIENTES,
            receta=self.receta,nodos=nodos,orden_topologico=orden,consulta_anclas=self.agenda.doc['consulta_plan'],
            ejecucion=self.agenda.doc['secuencia'],ensayos=self.ensayos,revisiones=self.revisiones,
            consultas=self.n,estrategias=self.estrategias,tiempo_s=self.tiempo(),limite_s=round(self.fin-self.inicio),
            entrega=entrega)
        publicar_grafo(self.out,datos)

"""El modelo extrae requisitos de quien encarga. La biblioteca realiza y comprueba la variante."""
import re,unicodedata
from local2b import enum,obj,guardar,jsonp,Rechazo,M
def simple(t):
    return ' '+' '.join(re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFKD',t.lower()).encode('ascii','ignore').decode()).split())+' '
alias={'norte':'N','sur':'S','este':'E','oeste':'O'}
acabados={'nogal':'nogal','roble':'roble','greige':'greige','laton':'laton','acero':'inox','negro':'carbon'}
def pedir_cliente(s):
    formato=obj(pared_estufa=enum(['libre',*alias]),frentes=enum(['libre','nogal','greige','roble']),tiradores=enum(['libre','laton','acero','negro']))
    req=('Extraé requisitos del texto, sin inventar. Si no especifica el valor, escribí libre. '
         'pared_estufa es el punto cardinal del muro de la estufa. frentes es el acabado de las puertas de la cocina. tiradores es el metal o color de los tiradores. '
         'Ignorá las preferencias de otros muebles. Texto del cliente:\n'+s.meta)
    declaracion=s.pedir('preferencias',req,formato,salida=102)
    msg=simple(s.meta)
    reconocidas={};avisos=[]
    # Solo se interpretan pedidos afirmativos con una selección por propiedad.
    if re.search(r'\b(no|sin|excepto|salvo|evita|evitar|menos|descarto|descartar|nunca|tampoco)\b', msg):
        avisos.append('Reescribí el encargo en positivo. El perfil de cliente no aplica exclusiones.')
    detectados={}
    for k,opciones in formato['properties'].items():
        vals=[a for a in opciones['enum']if a!='libre'and simple(a)in msg]
        if k=='pared_estufa':
            vals=[v for v in vals if re.search(r'\b(?:pared|muro|lado|costado|hacia|al|orientada|sobre|estufa)(?: de| del| el| la| al| hacia| a){0,3} '+v+r'\b',msg)]
        if len(vals)>1:avisos.append('Hay varias preferencias posibles para '+k+'. Indicá una sola.')
        if vals:detectados[k]=vals
        if vals and declaracion[k] not in vals:avisos.append('La lectura de Qwen y el pedido difieren en '+k+'. Revisá el texto.')
    for k,v in declaracion.items():
        if v=='libre':continue
        if v not in detectados.get(k,[]):
            avisos.append('Sin respaldo literal en la meta para '+k)
            continue
        reconocidas[k]=v
    guardar(s.out/'preferencias.json',dict(orden=s.meta,expuesto=declaracion,aplicado={}if avisos else reconocidas,advertencias=avisos))
    if avisos:raise ValueError(' '.join(avisos))
    if not reconocidas:raise ValueError('Indicá una pared para la estufa, un acabado de los frentes o el material de los tiradores. El modo Casa completa acepta una planta sin estas preferencias.')
    s.evento('Preferencias expresas',**reconocidas)
    return reconocidas
def acabado_cocina(doc,criterios):
    sustituciones={}
    for clave,anterior in [('frentes','greige'),('tiradores','laton')]:
        if clave in criterios:sustituciones[anterior]=acabados[criterios[clave]]
    if not sustituciones:return 0
    mats=doc['materiales']
    from grafo.escena import paleta
    from grafo.versiones import inicial,parametros
    from grafo import firma
    for k in sustituciones.values():
        if k not in mats:mats[k]=paleta(parametros(inicial())['materia'])[k]
    ids={e['id']for e in doc['complementos']}|{'fregadero','vitrina'}
    n=0
    for p in doc['piezas']:
        # Filtrar barras y sus bases por las cotas de las familias de la biblioteca.
        # Se conservan los perfiles de la vitrina, la grifería y los accesorios sueltos.
        medidas=sorted(p.get('d',[]))
        if p['m']=='laton' and not (p['tipo']=='caja'and medidas[:2] in ([10,11],[10,10],[13,14],[12,13],[12,14])):continue
        if p['m']=='greige' and (p['grupo']=='vitrina'or not medidas or medidas[0]>19):continue
        if p['grupo']in ids and p['m']in sustituciones:
            if p['m']!=sustituciones[p['m']]:n+=1
            p['m']=sustituciones[p['m']]
    if firma([{k:v for k,v in item.items()if k!='m'}for item in doc['piezas']])!=doc['huella_geometria']:
        raise ValueError('La selección de acabados afectó la forma.')
    doc['huella_acabados']=firma(mats)
    doc['variante_cocina']=dict(seleccion=criterios,elementos_remapeados=n,
        huella_asignacion=firma([(p['grupo'],p['m'])for p in doc['piezas']]))
    return n
def filtrar(zona,candidatos,preferencias):
    if zona!='cocina' or 'pared_estufa' not in preferencias:return candidatos
    pared=alias[preferencias['pared_estufa']]
    posibles=[a for a in candidatos if a['esc']['estufa']['propuesta'][0]==pared]
    if not posibles:raise ValueError('El muestreo no encontró ubicación admisible para la estufa en la pared solicitada. No se cambió el pedido.')
    return posibles

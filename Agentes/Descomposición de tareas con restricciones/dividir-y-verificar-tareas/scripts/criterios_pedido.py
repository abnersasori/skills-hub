"""Condiciones espaciales explícitas. Sólo se activan ante relaciones reconocidas del encargo.
No contiene datos de ninguna vivienda ni propone ubicaciones. Las unidades del motor son mm."""
import re,unicodedata

def normal(texto):
    return ''.join(c for c in unicodedata.normalize('NFD',texto.lower())if not unicodedata.combining(c))

def extraer(texto,catalogo):
    nombres={x.replace('_',' '):x for x in catalogo}
    alias={'televisor':'tv','television':'tv','refrigerador':'nevera','lavaplatos':'fregadero','tarja':'fregadero','cama doble':'cama',
           'cama individual':'cama_2','mesa de centro':'centro','mesa de noche':'mesa_noche','mesita de noche':'mesa_noche',
           'mesa de comedor':'comedor','sillon':'sofa','estacion de trabajo':'escritorio','lavamanos':'lavabo'}
    nombres.update({x:y for x,y in alias.items()if y in catalogo})
    nombre='(?:'+'|'.join(re.escape(x)for x in sorted(nombres,key=len,reverse=True))+')'
    frente=r'(?:frente\s+(?:a|al)|enfrente\s+(?:de|del)|mirando\s+(?:a|al)|enfrentad[oa]\s+(?:a|al))'
    ventana=r'(?:debajo\s+(?:de|del)|bajo|junto\s+(?:a|al)|pegad[oa]\s+(?:a|al))'
    pared=r'(?:sobre|en|contra|pegad[oa]\s+a|apoyad[oa]\s+en)\s+(?:la\s+|el\s+)?(?:pared|muro)(?:\s+del)?\s+(norte|sur|este|oeste)'
    reglas=[]
    def registrar(**r):
        if r not in reglas:reglas.append(r)
    for frase in re.split(r'[,.;\n]|\s+y\s+',normal(texto)):
        if re.search(r'\b(?:no|evita|evitar|menos|sin|salvo|nunca|excepto|ni)\b',frase):continue
        frase=' '.join(frase.split())
        for m in re.finditer(r'\b('+nombre+r')\s+(?:quede\s+|va\s+|este\s+)?('+ventana+r')\s+(?:(?:una|la)\s+)?ventana\b',frase):
            k=nombres[m[1]];tipo='centro_en_ventana'if 'bajo'in m[2]else 'proyeccion_en_ventana'
            registrar(tipo=tipo,a=k)
        for m in re.finditer(r'\b('+nombre+r')\s+(?:quede\s+|va\s+|este\s+)?'+frente+r'\s+(?:(?:el|la|un|una)\s+)?('+nombre+r')\b',frase):
            a,b=nombres[m[1]],nombres[m[2]]
            if a!=b and catalogo[a][-1]==catalogo[b][-1]:registrar(tipo='frente',a=a,b=b)
        for m in re.finditer(r'\b('+nombre+r')\s+(?:quede\s+|va\s+|este\s+)?'+pared+r'\b',frase):
            registrar(tipo='pared',a=nombres[m[1]],pared=m[2][0].upper())
    return reglas

def frente(z,q):
    i,j=z['normal'];e=0 if j else 1
    if q['normal']!=[-i,-j]:return False
    if (q['centro'][0]-z['centro'][0])*i+(q['centro'][1]-z['centro'][1])*j<=0:return False
    # Un cruce de pocos centímetros deja un objeto de lado. Ambos ejes deben caer
    # sobre el ancho frontal del otro. Es un criterio de diseño, no una norma.
    return abs(z['centro'][e]-q['centro'][e])<=min(z['caja'][e+2],q['caja'][e+2])/2

def proyeccion(z,amb,huecos,centrado):
    x,y,w,h=amb;l=z['propuesta'][0];e=0 if l in 'NS'else 1
    pared={'N':y,'S':y+h,'O':x,'E':x+w}[l]
    a=z['caja'][e];b=a+z['caja'][e+2]
    # El fondo adyacente excluye mesas flotantes en el centro del cuarto.
    if z['propuesta'][2]>320:return False
    for v in huecos:
        if v['tipo']!='ventana'or v['horizontal']!=(e==0)or [v['cx'],v['cy']][1-e]!=pared:continue
        if centrado:
            if z['alto']<=v['base'] and v['desde']<=(a+b)/2<=v['hasta']:return True
        elif min(v['hasta'],b)>max(v['desde'],a):return True
    return False

def individual(reglas,z,p,hs):
    n=z['zona']
    for r in reglas:
        if z['id']!=r['a']:continue
        t=r['tipo']
        if t=='pared' and z['propuesta'][0]!=r['pared']:return 'pared solicitada'
        if t.endswith('_en_ventana')and not proyeccion(z,p['zonas'][n],hs[n],t=='centro_en_ventana'):return 'ventana solicitada'
    return ''

def pendientes_frente(reglas,k):
    for r in reglas:
        if r['tipo']=='frente'and k in (r['a'],r['b']):yield r['a']if k==r['b']else r['b']

def evaluar(reglas,estado,p,hs):
    detalles=[]
    for r in reglas:
        a=estado[r['a']]
        ok=frente(a,estado[r['b']]) if r['tipo']=='frente'else not individual([r],a,p,hs)
        detalles.append(dict(**r,cumple=ok))
    return detalles

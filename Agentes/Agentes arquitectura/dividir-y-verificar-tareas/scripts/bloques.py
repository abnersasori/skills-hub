"""Plan por bloques. Python 3.10+. Conserva la elección del agente y las opciones descartadas."""
from pathlib import Path
import json,time,re,math,hashlib,itertools,sys
from graphlib import TopologicalSorter

def leer(f):
    return json.loads(Path(f).read_text('utf-8-sig'))
def huella(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def grabar(path,obj):
    data=json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)
    tmp=path.with_suffix('.en-curso')
    tmp.write_bytes((data+'\n').encode('utf8'))
    tmp.replace(path)
def inter(a,b):
    return all(min(a[i]+a[i+2],b[i]+b[i+2])>max(a[i],b[i])+.05 for i in (0,1))
def pose(s):
    if isinstance(s,str):
        g=re.fullmatch(r'([NESO])(\d+(?:\.\d+)?)(?:\+(\d+(?:\.\d+)?))?',s.upper())
        if not g:raise ValueError(f'Usá pared, porcentaje y retiro opcional. Revisá {s!r}')
        l,u,v=g.groups();s=[l,float(u),float(v or 0)]
    if (not isinstance(s,(list,tuple)) or len(s)!=3 or s[0] not in ('N','E','S','O')
      or not all(type(f)in (float,int) and math.isfinite(f)for f in s[1:]) or
      not 0<=s[1]<=100 or not s[2]>=0):raise ValueError('Posición inválida '+str(s))
    return list(s)
def ubicar(amb,dato,q):
    x,y,w,h=amb;ancho,fondo,alto,reserva,z=dato
    pared,u,t=pose(q)
    dx,dy=(ancho,fondo)if pared in ('N','S')else(fondo,ancho)
    mx,my={'N':(0,1),'E':(-1,0),'S':(0,-1),'O':(1,0)}[pared]
    px=100+(w-dx-200)*u/100 if not mx else (100+t if mx>0 else w-dx-100-t)
    py=100+(h-dy-200)*u/100 if not my else (100+t if my>0 else h-dy-100-t)
    a,b=round(x+px),round(y+py)
    cx,cy=a+dx/2,b+dy/2
    fr=min(780,ancho-22)
    fx,fy=(reserva,fr)if mx else(fr,reserva)
    return dict(caja=[a,b,dx,dy],centro=[cx,cy],normal=[mx,my],alto=alto,
        giro={'N':0,'S':180,'E':90,'O':-90}[pared],
        frente=[cx+mx*(dx+reserva)/2-fx/2,cy+my*(dy+reserva)/2-fy/2,fx,fy])
class Agenda:
    """Los nodos, las aristas y la métrica dependen del documento de entrada."""
    def __init__(self,raiz='.',meta=None,prioridad=(),maximo=6):
        self.r=Path(raiz).resolve()
        plano=self.plano=leer(self.r/'plano.json')
        self.catalogo=leer(self.r/'programa.json')['catalogo']
        if plano['unidad']!='mm':raise ValueError('Se requieren milímetros')
        self.meta=meta or (self.r/'encargo.md').read_text('utf-8-sig')
        zonas=plano['zonas']
        self.zonas={z:[k for k,d in self.catalogo.items()if d[-1]==z] for z in zonas}
        self.zonas={k:v for k,v in self.zonas.items()if v}
        if sum(map(len,self.zonas.values()))!=len(self.catalogo):raise ValueError('Programa sin zona')
        self.ofertas={};self.validos={};self.rechazos={};self.historial=[];self.tope=max(1,min(8,maximo))
        self.huecos={n:[]for n in self.zonas}
        for n in self.zonas:
            x,y,w,h=zonas[n]
            for m in plano['muros']:
                a,b,c,d=m['linea']
                if not (a==c or b==d):raise ValueError('El plano debe ser ortogonal')
                normal=0 if a==c else 1
                coord=(a,b)[normal];p0=(x,y)[normal];p1=(x+w,y+h)[normal]
                if coord not in (p0,p1):continue
                pared=(('O','E'),('N','S'))[normal][int(coord==p1)]
                otro=1-normal
                for v in m['huecos']:
                    lo=max(v['desde'],(x,y)[otro]);hi=min(v['hasta'],(x+w,y+h)[otro])
                    if hi<=lo:continue
                    self.huecos[n].append(dict(id=v['id'],tipo=v['tipo'],pared=pared,desde=lo,hasta=hi,base=v.get('base',0)))
        self.orden=list(dict.fromkeys([*prioridad,*sorted(self.zonas,key=lambda z:-len(self.huecos[z])-len(self.zonas[z]))]))
        if set(self.orden)!=set(self.zonas):raise ValueError('Prioridades desconocidas')
        g=self.grafo={'meta':[],'plano':['meta']}
        for z in self.orden:
            g['objetivo/'+z]=['plano']
            for k in self.zonas[z]:g['pieza/'+k]=['objetivo/'+z]
            g['revisar/'+z]=['pieza/'+k for k in self.zonas[z]]
        g['distribucion']=['revisar/'+z for z in self.orden]
        g.update(geometria=['distribucion'],materiales=['geometria'],luz=['materiales'],camaras=['geometria'],guion=['distribucion'],video=['luz','camaras','guion'],entrega=['video'])
        self.itinerario=list(TopologicalSorter(g).static_order())
        self.base=huella([self.meta,self.plano,self.catalogo,self.grafo])
    def bloque(self,z):
        if z not in self.zonas:raise ValueError(z)
        return dict(zona=z,cotas=self.plano['zonas'][z],huecos=self.huecos[z],
            pendientes={k:self.catalogo[k][:-1]for k in self.zonas[z]if k not in self.validos},
            vigentes={k:self.validos[k] for k in self.zonas[z]if k in self.validos},rechazo=self.rechazos.get(z,[]))
    def evaluar(self,z,eleccion):
        x,y,w,h=self.plano['zonas'][z]
        cuerpos={k:ubicar([x,y,w,h],self.catalogo[k],v)for k,v in eleccion.items()}
        faltas=[];avisos=[]
        for k,r in cuerpos.items():
            a,b,dx,dy=r['caja']
            if a<x+100 or b<y+100 or a+dx>x+w-100 or b+dy>y+h-100:faltas.append([k,'fuera de zona'])
            for v in self.huecos[z]:
                lo,hi=v['desde'],v['hasta'];l=v['pared'];alto=v['base']
                if v['tipo']=='ventana' and r['alto']<=alto:continue
                prof=160 if v['tipo']=='ventana'else 700
                reserva={'N':[lo,y,hi-lo,prof],'S':[lo,y+h-prof,hi-lo,prof],
                    'E':[x+w-prof,lo,prof,hi-lo],'O':[x,lo,prof,hi-lo]}[l]
                if inter(r['caja'],reserva):
                    (avisos if v['tipo']=='ventana'else faltas).append([k,v['id']])
        for u,t in itertools.combinations(cuerpos,2):
            a,b=cuerpos[u],cuerpos[t]
            if inter(a['caja'],b['caja']):faltas.append([u,t,'solape'])
            elif inter(a['frente'],b['caja'])or inter(b['frente'],a['caja']):avisos.append([u,t,'revisar frente'])
        return faltas,avisos,cuerpos
    def proponer(self,ideas):
        # Una oferta puede ser una pose, o hasta ocho alternativas explícitas del agente.
        for k,f in ideas.items():
            if k not in self.catalogo:raise ValueError('Grupo desconocido '+str(k))
            alternativas=f.split()if isinstance(f,str)else ([f]if len(f)==3 and isinstance(f[1],(int,float))else f)
            if not 1<=len(alternativas)<=self.tope:raise ValueError(k+' tiene demasiadas alternativas o ninguna')
            self.ofertas[k]=[pose(p)for p in alternativas]
        for z in self.orden:
            ks=[k for k in self.zonas[z] if k in self.ofertas]
            if not set(ks)&set(ideas):continue
            origen=self.bloque(z);minimo=None
            # El programa nunca agrega una posición a las del agente.
            for contador,comb in enumerate(itertools.islice(itertools.product(*(self.ofertas[k]for k in ks)),256)):
                sel=dict(zip(ks,comb))
                errores,avisos,cuerpos=self.evaluar(z,sel)
                coste=(len(errores),len(avisos),contador)
                if minimo is None or coste<minimo[0]:minimo=(coste,sel,errores,avisos,cuerpos)
                if coste[:2]==(0,0):break
            _,sel,errores,avisos,cuerpos=minimo
            if errores:self.rechazos[z]=errores
            else:
                self.validos.update(sel);self.rechazos.pop(z,None)
            self.historial.append(dict(t=time.time(),entrada=origen,opciones={k:self.ofertas[k]for k in ks},examinadas=contador+1,
              seleccion=sel,aceptada=not errores,errores=errores,avisos=avisos,
              ajustadas=[k for k in ks if sel[k]!=self.ofertas[k][0]]))
        return self.registrar()
    def registrar(self):
        pendientes=[k for k in self.catalogo if k not in self.validos]
        resumen=dict(pendientes=pendientes,rechazos=self.rechazos,aceptadas=len(self.validos))
        grabar(self.r/'estado-bloques.json',dict(huella=self.base,grafo=self.grafo,orden=self.itinerario,
            decisiones=self.validos,ofertas=self.ofertas,registro=self.historial,**resumen))
        return resumen
    def retomar(self):
        r=leer(self.r/'estado-bloques.json')
        if r['huella']!=self.base:raise ValueError('Cambió el plano, la meta o el grafo')
        self.ofertas=r['ofertas'];self.historial=r['registro'];self.validos=r['decisiones'];self.rechazos=r['rechazos']
        return self
    def cerrar(self,motivo):
        estado=self.registrar()
        if estado['pendientes']or estado['rechazos']:raise ValueError(estado)
        salida={};avisos={}
        for z,ks in self.zonas.items():
            er,av,geom=self.evaluar(z,{k:self.validos[k]for k in ks})
            if er:raise ValueError(er)
            avisos[z]=av;salida.update(geom)
        d=dict(distribucion=self.validos,motivo=motivo)
        path=self.r/'decision.json'
        if path.exists()and leer(path)!=d:raise ValueError('La decisión inicial está sellada')
        if not path.exists():grabar(path,d)
        grabar(self.r/'cajas.json',salida)
        grabar(self.r/'control-bloques.json',dict(huella=huella(d),zonas=len(self.zonas),grupos=len(salida),avisos=avisos,
          limite='Huella de mobiliario y reserva rectangular de acceso. Los giros, la malla construida y las rutas requieren auditoría posterior.'))
        return salida
if __name__=='__main__':
    p=Agenda()
    if (p.r/'estado-bloques.json').exists():p.retomar()
    if len(sys.argv)==1:
        for zona in p.orden:print(json.dumps(p.bloque(zona),ensure_ascii=False,separators=(',',':')))
    else:
        paso=leer(sys.argv[1])
        r=p.proponer(paso['ideas']);print(json.dumps(r,ensure_ascii=False))
        if not r['pendientes']and not r['rechazos'] and paso.get('motivo'):p.cerrar(paso['motivo'])

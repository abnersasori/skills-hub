"""Plano ortogonal rotulado. La fuente es un PNG, nunca una distribución guardada."""
from pathlib import Path
import difflib,re,subprocess,shutil,os,unicodedata
import numpy as np,cv2 as cv
cv.setNumThreads(1)
def tramos(mask):
    d=np.diff(np.r_[0,np.asarray(mask,dtype=np.int8),0])
    return [(int(i),int(j)) for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0])]
def normal(s):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.casefold()))
def texto(f):
    exe=shutil.which('tesseract')or r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    m=np.where(cv.cvtColor(f,cv.COLOR_BGR2GRAY)<183,0,255).astype('uint8')
    p=cv.resize(m,None,fx=2.5,fy=2.5,interpolation=cv.INTER_CUBIC)
    paquete=Path(__file__).resolve().parents[1]
    if (paquete/'kit.json').is_file():
        from tesserocr import PyTessBaseAPI,PSM
        from contextlib import chdir
        from PIL import Image
        # La biblioteca nativa de OCR de Windows no abre algunas rutas Unicode.
        # El proceso de lectura es exclusivo. Se restaura el directorio incluso ante error.
        with chdir(paquete/'datos/tessdata'), PyTessBaseAPI(path='.'+os.sep,lang='eng',psm=PSM.SPARSE_TEXT) as api:
            api.SetImage(Image.fromarray(p))
            api.Recognize(timeout=25000)
            lineas=api.GetTSVText(0).splitlines()
    else:
        t=subprocess.run([exe,'stdin','stdout','--psm','11','tsv'],input=cv.imencode('.png',p)[1].tobytes(),
                         env={**os.environ,'OMP_THREAD_LIMIT':'1'},capture_output=True,
                         creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=25,check=True)
        lineas=t.stdout.decode('utf8').splitlines()[1:]
    for line in lineas:
        cols=line.split('\t')
        if len(cols)<12 or cols[0]!='5':continue
        x,y,w,h=(int(z)/2.5 for z in cols[6:10])
        yield x+w/2,y+h/2,cols[11].strip()
def leer_png(path):
    from grafo.plano import NOMBRES,comprobar_plano
    from PIL import Image
    with Image.open(path)as pic:
        if pic.format!='PNG' or pic.width*pic.height>5400000:raise ValueError('Usá una planta PNG legible de hasta 5,4 megapíxeles.')
    f=cv.imdecode(np.frombuffer(Path(path).read_bytes(),np.uint8),cv.IMREAD_COLOR)
    alto,ancho=f.shape[:2];m=f.max(2)<94
    az,ve,ro=cv.split(f.astype('int16'));vid=(ve-ro>34)&(az-ro>28)&(ve<192)
    arco=(ro-ve>36)&(ve-az>13)&(ro>128)
    ys=[(i,j)for i,j in tramos(m.mean(1)>.25)if j-i>=3]
    xs=[(i,j)for i,j in tramos(m.mean(0)>.078)if j-i>=3]
    if len(ys)<2 or len(xs)<2:raise ValueError('Faltan ejes de muro. Se necesitan franjas horizontales rectangulares.')
    medio=lambda t:sum(t)/2
    palabras=list(texto(f));lect=[];zonas={};altos=[0];anchos=[];filas=[]
    for j,(a,b) in enumerate(zip(ys,ys[1:])):
        # Un muro de otra franja puede proyectarse a pocos píxeles del de esta fila.
        # Medir cada eje vertical en su propio intervalo conserva espesor y posición.
        franja=m[a[1]:b[0],:]
        if franja.shape[0]<3:raise ValueError('Falta espacio entre ejes horizontales.')
        internos=[(i,t)for i,t in tramos(franja.mean(0)>.21)
                  if t-i>=3 and i>=xs[0][1] and t<=xs[-1][0]]
        if any(franja[:,i:t].mean()<=.21 for i,t in (xs[0],xs[-1])):
            raise ValueError('La franja de estancias no cierra.')
        divisores=[xs[0],*internos,xs[-1]]
        nivel=set();largo=0;grupos=[]
        for l,r in zip(divisores,divisores[1:]):
            cx=(medio(l)+medio(r))*.5;cy=(medio(a)+medio(b))*.5
            palabras_centro=[(x,y,t)for x,y,t in palabras if abs(x-cx)<min(150,(r[0]-l[1])*.42) and abs(y-cy)<min(70,(b[0]-a[1])*.36)]
            dims=sorted((x,y,int(t))for x,y,t in palabras_centro if re.fullmatch('[0-9]{4,5}',t))
            if len(dims)!=2:raise ValueError('Faltan cotas inequívocas en la zona alrededor de '+str((cx,cy)))
            w,h=[n for _,_,n in dims]
            titulo=' '.join(t for x,y,t in sorted(palabras_centro) if y<min(q[1]for q in dims)-7)
            pares=sorted([(difflib.SequenceMatcher(a=normal(titulo),b=normal(v)).ratio(),k)for k,v in NOMBRES.items()],reverse=True)
            calidad,nombre=pares[0]
            if calidad<.70 or nombre in zonas or calidad-pares[1][0]<.08:raise ValueError('Revisá este rótulo de la planta '+titulo)
            lect.append(dict(rotulo=titulo,zona=nombre,ancho=w,fondo=h,confianza_nombre=round(calidad,3)))
            zonas[nombre]=[largo,altos[-1],w,h];grupos.append((l,largo));largo+=w;nivel.add(h)
        if len(nivel)!=1:raise ValueError('Las alturas de la fila no cuadran entre sí.')
        grupos.append((divisores[-1],largo));filas.append(grupos)
        altos.append(altos[-1]+nivel.pop());anchos.append(largo)
    if len(set(anchos))!=1 or set(zonas)!=set(NOMBRES):raise ValueError('La planta no cierra con los siete recintos de la biblioteca.')
    W=anchos[0];H=altos[-1]
    origen=[medio(xs[0]),medio(ys[0])]
    escala=[W/(medio(xs[-1])-origen[0]),H/(medio(ys[-1])-origen[1])]
    errores=[abs((medio(x)-origen[0])*escala[0]-v)for fila in filas for x,v in fila]
    errores.extend(abs((medio(y)-origen[1])*escala[1]-v)for y,v in zip(ys,altos))
    if max(errores)>max(escala)*2.3:raise ValueError('La escala de los muros no respalda las cotas del texto.')
    muros=[];cuentas={'ventana':0,'puerta':0,'paso':0};notas=[]
    def muro(hor,eje,offset,inicio,fin,interior):
        q=0 if hor else 1
        maps=[z if hor else z.T for z in (m,vid,arco)]
        i,j=eje;ctr=round(medio(eje));z0=round(origen[q]+inicio/escala[q]);z1=round(origen[q]+fin/escala[q])
        huecos=[]
        for l,r in tramos(maps[0][i:j,z0:z1].mean(0)<.30):
            if (r-l)*escala[q]<287:continue
            l+=z0;r+=z0
            ini=max(inicio,round((l-origen[q])*escala[q]));tope=min(fin,round((r-origen[q])*escala[q]))
            vent=maps[1][i-2:j+2,l:r].any(0).mean()>.45
            tr=[]
            for extremo,mano in [(l,'min'),(r,'max')]:
                for giro in [-1,1]:
                    u,v=sorted((ctr+giro*3,ctr+giro*round((r-l)*.92)))
                    line=maps[2][max(0,u):min(len(maps[2]),v),extremo-4:extremo+5]
                    tr.append((float(line.any(1).mean())if line.size else 0,mano,giro))
            valor,mano,giro=max(tr)
            clase='ventana'if vent else 'puerta' if valor>.68 else 'paso'
            cuentas[clase]+=1
            hueco=dict(id={'ventana':'V','puerta':'P','paso':'A'}[clase]+str(cuentas[clase]),tipo=clase,desde=ini,hasta=tope,base=0,alto=2350)
            if clase=='puerta':hueco.update(bisagra=mano,giro=giro,alto=2120)
            elif clase=='ventana':
                alto_antepecho=730
                for k in ('cocina','bano'):
                    x,y,w,h=zonas[k];v=(ini+tope)/2
                    if (hor and y<=offset<=y+h and x<v<x+w)or(not hor and x<=offset<=x+w and y<v<y+h):
                        alto_antepecho=1100 if k=='cocina'else 1350
                hueco.update(base=alto_antepecho,alto=2300-alto_antepecho)
            notas.append([hueco['id'],l,r,round(valor,2)])
            huecos.append(hueco)
        muros.append(dict(id='M'+str(len(muros)+1),linea=([inicio,offset,fin,offset]if hor else [offset,inicio,offset,fin]),
            interior=interior,espesor=round((j-i)*escala[1-q]),huecos=huecos))
    for i,b in enumerate(ys):muro(True,b,altos[i],0,W,-1 if i==len(ys)-1 else 1)
    for i in (0,-1):muro(False,xs[i],0 if i==0 else W,0,H,1 if i==0 else -1)
    for j,fila in enumerate(filas):
        for ref,v in fila[1:-1]:muro(False,ref,v,altos[j],altos[j+1],1)
    base=dict(formato='plano/1',unidad='mm',nombre='Vivienda desde planta · Qwen local',envolvente=[W,H],zonas=zonas,muros=muros)
    comprobar_plano(base)
    if not any(h['tipo']=='puerta' for r in muros for h in r['huecos']):raise ValueError('Falta una entrada legible.')
    return base,dict(zonas=lect,vanos=cuentas,ejes_desvio_mm=max(errores),origen_px=origen,mm_por_pixel=escala,huecos_px=notas,
        supuestos='Cotas de estancia por OCR. Vanos y espesores medidos en píxeles. Las alturas y los antepechos se suponen para la visualización. Números de hueco en orden de detección.')

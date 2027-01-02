"""Representación de los estados del grafo. Se dibuja en memoria una vista por consulta."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
from grafo.plano import segmentos,vanos,NOMBRES
@lru_cache(maxsize=60)
def letra(n):
    for f in (Path(__file__).resolve().parents[1]/'assets/DejaVuSans-Bold.ttf',
              Path('C:/Windows/Fonts/segoeuib.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')):
        if f.is_file():return ImageFont.truetype(str(f),n)
    return ImageFont.load_default(size=n)
DARK='#153a37';CLR='#f8f6f0';VERDE='#237e69';NAR='#c95422';PALE='#f9e1c9'
def dibujar(dr,p,esc,box,area=None,nuevas=(),tramos=(),rotular=False,etiquetas=False):
    x,y,w,h=box;w0,h0=p['envolvente']
    X,Y,W,H=p['zonas'][area] if area else (0,0,w0,h0)
    escalar=min((w-10)/W,(h-10)/H)
    def punto(a,b):return (round(x+w/2+(a-X-W/2)*escalar),round(y+h/2+(b-Y-H/2)*escalar))
    def dentro(a,b,t,g):return a<=X+W and b<=Y+H and a+t>=X and b+g>=Y
    def rect(a,b,t,g,col,borde=None,red=0):
        l,m=punto(max(X-85,a),max(Y-85,b));u,v=punto(min(X+W+85,a+t),min(Y+85+H,b+g))
        if l<=u and m<=v:dr.rounded_rectangle((l,m,u,v),red,fill=col,outline=borde)
    rect(X,Y,W,H,'#fbfcfa',DARK)
    if rotular:rect(*p['zonas'][rotular],PALE)
    for a,b,t,g in segmentos(p):
        if dentro(a-t/2,b-g/2,t,g):rect(a-t/2,b-g/2,t,g,DARK)
    for z in vanos(p):
        cx,cy=z['cx'],z['cy']
        if not dentro(cx,cy,0,0):continue
        a,b=z['x'],z['y'];u,v=z['normal'];i,j=z['tangente'];L=z['ancho']
        if z['tipo']=='ventana':dr.line((punto(a,b),punto(a+i*L,b+j*L)),fill='#1682b3',width=max(2,int(72*escalar)))
        if z['tipo']=='puerta':dr.line((punto(a,b),punto(a+u*L,b+v*L)),fill='#ac6137',width=max(2,int(50*escalar)))
    for t in tramos:
        if t['superior']:continue
        if dentro(*t['caja']):rect(*t['caja'],'#c1a36b','#996b43')
    items=list(esc)
    for k,z in esc.items():
        if area and area!=z['zona']:continue
        a,b,t,g=z['caja'];xx=a+t/2;yy=b+g/2
        color=NAR if k in nuevas else VERDE
        rect(a,b,t,g,color,'#143c3c',max(1,int(38*escalar)))
        u,v=z['normal'];x1=xx+u*.42*t;y1=yy+v*.42*g
        dr.line((punto(x1-v*.24*t,y1-u*.24*g),punto(x1+v*.24*t,y1+u*.24*g)),fill='#fcda77',width=max(1,int(47*escalar)))
        if etiquetas:
            num=str(list(etiquetas).index(k)+1)if k in etiquetas else ''
            if num:dr.text(punto(xx,yy),num,'white',font=letra(max(10,min(15,int(escalar*310)))),anchor='mm')
    return punto
def vista(p,estado,area,opciones,claves):
    # Un tablero que cabe holgadamente en una consulta visual del modelo pequeño.
    img=Image.new('RGB',(464,384),CLR);dr=ImageDraw.Draw(img)
    dr.text((9,3),'Casa actual',DARK,font=letra(15))
    dibujar(dr,p,estado,(6,27,217,155),rotular=area)
    for j,opt in enumerate(opciones):
        x,y=[(233,0),(0,192),(233,192)][j];nombre='ABC'[j]
        dr.text((x+8,y+4),nombre+'   '+NOMBRES[area],NAR,font=letra(14))
        e={**estado,**{k:opt['esc'][k]for k in claves}}
        dibujar(dr,p,e,(x+7,y+24,215,162),area,claves,etiquetas=claves)
    dr.line((231,0,231,384),'#abbfb9');dr.line((0,191,464,191),'#abbfb9')
    return img
def resumen(p,estado,marcar=None,tramos=(),ancho=510):
    h=round(ancho*p['envolvente'][1]/p['envolvente'][0])
    img=Image.new('RGB',(ancho,h),CLR)
    dibujar(ImageDraw.Draw(img),p,estado,(1,1,ancho-2,h-2),rotular=marcar,tramos=tramos)
    return img

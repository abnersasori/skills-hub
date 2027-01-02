"""Comprobación visual local del objeto recién generado. Sin comunicar la respuesta esperada."""
from vistas_qwen import *
from local2b import *
def tarjeta(p,e,tramos,archivo):
    w=320
    img=Image.new('RGB',(w,w),'#f1f3ed');dr=ImageDraw.Draw(img)
    dibujar(dr,p,e,(25,25,w-50,w-50),'cocina',nuevas=['estufa'],tramos=tramos)
    for x,y,t in [(160,13,'NORTE'),(160,307,'SUR'),(13,160,'O'),(307,160,'E')]:
        dr.text((x,y),t,DARK,font=letra(16),anchor='mm')
    img.save(archivo)
def observar(s,p,e,doc):
    p0=s.out/f'cocina-real-{s.n+1:02}.png'
    tarjeta(p,e,doc['complementos'],p0)
    msg='Observá la planta. Los muebles son verdes y el rectángulo naranja marca la estufa. ¿Qué muro toca el costado largo trasero del único rectángulo naranja? Arriba es norte, abajo sur, izquierda oeste y derecha este. Si no hay imagen respondé sin imagen.'
    # No se muestran al lector visual el pedido del cliente ni las órdenes de montaje.
    r=s.pedir('lectura-visual',msg,obj(muro=enum(['norte','sur','este','oeste','sin imagen'])),p0,52)
    esperado={'N':'norte','S':'sur','E':'este','O':'oeste'}[e['estufa']['propuesta'][0]]
    decision=dict(lectura=r['muro'],medida=esperado,coincide=r['muro']==esperado,vista=p0.name)
    s.evento('Contrastar vista con geometría',**decision)
    guardar(s.out/'vista-comprobada.json',decision)
    return decision

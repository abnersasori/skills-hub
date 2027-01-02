"""Resolución local exacta de los dos montajes 07. Python 3.10+, sin paquetes, sin red y sin instalar la aplicación."""
from pathlib import Path
import argparse, hashlib, json, re, sys

BASE=Path(__file__).resolve().parent.parent
def exigir(ok,mensaje):
    if not ok: raise ValueError(mensaje)
def leer():
    return json.loads((BASE/'assets/montaje.json').read_text(encoding='utf-8-sig'))
def a_ms(s):
    m=re.fullmatch(r'(?:(\d{1,3}):)?(\d{1,3}):([0-5]\d)(?:[.,](\d{1,3}))?',s)
    exigir(m and (not m[1] or int(m[2])<60),'Usá MM:SS o HH:MM:SS, con hasta tres decimales.')
    return (int(m[1]or 0)*3600+int(m[2])*60+int(m[3]))*1000+int((m[4]or'').ljust(3,'0'))
def ms(f):
    return (f*1000+12)//24
def marca(n):
    return f'{n//60000:02}:{n//1000%60:02}.{n%1000:03}'
def vista(x):
    y={k:v for k,v in x.items()if k not in ('fin_pared','fin_completa','pared','completa')}
    for k in ('pared','completa'):
        y[k]={'desde':marca(ms(x[k])),'hasta_sin_incluir':marca(ms(x['fin_'+k])),'cuadro_inicial':x[k]}
    y['grafo']=f"python -B scripts/consultar.py --nodo pared --frase {x['n']}"
    return y
def resolver(d,k,n):
    e=d[k]
    exigir(0<=n<ms(e['cuadros']),'Fuera de '+e['archivo']+' · duración '+marca(ms(e['cuadros'])))
    cuadro=min((n*24+11)//1000,e['cuadros']-1) # Comparar con límites redondeados a milisegundos.
    while cuadro+1<e['cuadros'] and ms(cuadro+1)<=n:cuadro+=1
    while cuadro>0 and ms(cuadro)>n:cuadro-=1
    cap=next(c for c in reversed(e['capitulos']) if c['desde']<=cuadro)
    corte=next((x for x in d['vistas']if x[k]<=cuadro<x['fin_'+k]),None)
    salida={'archivo':e['archivo'],'tiempo':marca(n),'cuadro':cuadro,'capitulo_visual':cap['nombre']}
    voz=next(((i,t)for i,t in enumerate(e['citas'],1)if t[0]<=n<t[1]),None)
    if voz:
        i,t=voz
        salida.update(subtitulo=i,inicio_voz=marca(t[0]),fin_voz=marca(t[1]),texto=t[2 if k=='pared' else 5])
        if k=='completa':
            salida.update(comando_de_la_frase=t[3],frase_en_clase=t[4])
            salida['video_de_origen']=t[7]
            salida['inicio_de_voz_en_origen']=t[8]
            if t[6]:salida['referencia_en_video_de_origen']=t[6]
    else:salida['texto']='Pausa entre subtítulos. No atribuir una frase a este instante.'
    if corte:
        otro='pared' if k=='completa' else 'completa'
        destino=cuadro-corte[k]+corte[otro]
        salida.update(vista=vista(corte),otro_montaje=d[otro]['archivo'],cuadro_equivalente=destino,tiempo_del_cuadro=marca(ms(destino)))
    else:salida['alcance']='Este plano no procede de la clase corta de la pared. No hay un segundo equivalente allí.'
    return salida
def verificar(d,ruta=None):
    exigir(d['formato']==1 and d['fps']==24 and len(d['vistas'])==22,'Datos de montaje incompatibles.')
    for k,frames,citas,cap in [('pared',7218,75,8),('completa',65048,433,63)]:
        e=d[k]
        exigir((e['cuadros'],len(e['citas']),len(e['capitulos']))==(frames,citas,cap),'Falta contenido en '+k)
        t=0
        for item in e['citas']:
            exigir(t<=item[0]<item[1]<=ms(frames),'Subtítulos solapados o fuera de rango.')
            t=item[1]
        if ruta is not None:
            p=ruta/e['archivo']
            exigir(p.stat().st_size==e['bytes'],'Longitud distinta de la publicada en '+p.name)
            h=hashlib.sha256()
            with p.open('rb')as f:
                for bloque in iter(lambda:f.read(1048576),b''):h.update(bloque)
            exigir(h.hexdigest()==e['sha256'],'No coincide la versión de '+p.name)
    t=0
    for n,x in enumerate(d['vistas'],1):
        exigir(x['n']==n and x['f4']==f'bypass pared {n}' and x['pared']==t,'Falta continuidad en vista '+str(n))
        t=x['fin_pared']
        tramo=next((m for m in d['montaje']if m['desde']<=x['pared']<t<=m['hasta']),None)
        exigir(tramo and tramo['final']-tramo['comienzo']==tramo['hasta']-tramo['desde'],'Falta un corte de la vista '+str(n))
        for lado in ('','fin_'):
            exigir(x[lado+'completa']-x[lado+'pared']==tramo['comienzo']-tramo['desde'],'Salto en la vista '+str(n))
        for k in ('pared','completa'):
            a,b=ms(x[k]),ms(x['fin_'+k])
            z=[i for i in d[k]['citas']if a<=(i[0]+i[1])//2<b]
            exigir(' '.join(i[2 if k=='pared' else 5]for i in z)==x['voz'],'Voz sin correspondencia en vista '+str(n))
            exigir(k!='completa' or all(i[3]==x['f4'] for i in z),'F4 incorrecto')
            for y in (a,b-1):
                exigir(resolver(d,k,y)['vista']['n']==n,'Error en el borde temporal.')
    exigir(t==7218,'Clase corta incompleta.')
    return {'vistas':22,'subtitulos':508,'capitulos':71,'bordes_probados':88,'videos_verificados_por_sha256':2 if ruta else 0}
def texto(s):
    if 'vistas' in s:return ' · '.join(str(v)+' '+k.replace('_',' ').replace('subtitulos','subtítulos').replace('capitulos','capítulos')for k,v in s.items())
    if 'indice' in s:
        return 'Vista    Clase corta    Película      Comando             Título\n'+'\n'.join(
            f"{x['n']:>3}      {x['pared']['desde']}      {x['completa']['desde']}     {x['f4']:<18}  {x['titulo']}"for x in s['indice'])
    partes=[]
    if 'archivo' in s:
        partes.extend([f"{s['archivo']}   {s['tiempo']}   Cuadro {s['cuadro']}",s['capitulo_visual'],s['texto']])
        if 'comando_de_la_frase'in s:partes.append(f"F4 de la frase   {s['comando_de_la_frase']}   ·   Frase {s['frase_en_clase']}")
        if 'tiempo_del_cuadro'in s:partes.append(f"Mismo cuadro en {s['otro_montaje']}   {s['tiempo_del_cuadro']}")
    if 'vista'in s:
        x=s['vista']
        partes.extend([f"\n{x['f4']}   ·   {x['titulo']}",'Inicio en clase   '+x['pared']['desde']+'   ·   En película   '+x['completa']['desde'],
        x['pregunta'],x['observar'],x['limite'],'Fuente   '+x['fuente']+'   '+x['url'],'Grafo   '+x['grafo']])
    if 'alcance'in s:partes.append(s['alcance'])
    return '\n'.join(partes)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--vista',type=int,metavar='1..22')
    g.add_argument('--indice',action='store_true')
    g.add_argument('--tiempo',metavar='MM:SS.mmm')
    g.add_argument('--verificar',action='store_true')
    p.add_argument('--edicion',choices=['completa','pared'])
    p.add_argument('--videos',type=Path,help='Carpeta con las dos películas originales para comparar sus SHA-256.')
    p.add_argument('--json',action='store_true')
    a=p.parse_args()
    if (a.tiempo is not None)!=(a.edicion is not None):p.error('Usá --tiempo junto con --edicion completa o --edicion pared.')
    if a.videos and not a.verificar:p.error('--videos requiere --verificar.')
    try:
        d=leer()
        if a.verificar:s=verificar(d,a.videos)
        elif a.indice:s={'indice':[vista(x)for x in d['vistas']]}
        elif a.vista is not None:
            exigir(1<=a.vista<=22,'Elegí una vista de 1 a 22.')
            s={'vista':vista(d['vistas'][a.vista-1])}
        else:s=resolver(d,a.edicion,a_ms(a.tiempo))
        print(json.dumps(s,ensure_ascii=False,indent=2) if a.json else texto(s))
    except (ValueError,KeyError,OSError,IndexError,TypeError,StopIteration)as ex:p.error(str(ex)or'Datos incompletos.')
if __name__=='__main__':main()

"""Lector de láminas y armado mediante el motor local de Furniture. Sin sesiones previas."""
import sys,time,copy,os,json
from pathlib import Path
from partir import agrupar,estimar
base=Path.home()/'Documents/Codex/2026-12-26/tu'
motor=base/'work/serie'
def ejecutar(destino, encargo, inicio, fin):
    sys.path.insert(0,str(motor))
    import integralFresnoQ as f
    from geometria import evaluar,ADECUADAS
    from PIL import Image
    f.dest=destino
    f.instalado()
    activo=any(r['digest']==f.DIG for r in f.apiq('ps')['models'])
    trazas=[]
    def evento(accion,**datos):
        reg=dict(t=round(time.monotonic()-inicio,3),accion=accion,**datos)
        trazas.append(reg)
        print(json.dumps(reg,ensure_ascii=False),flush=True)
        f.gr(destino/'plan.json',trazas)
    png=[f.a/x for x in ('plano-vacio.png','muebles.png')]
    carga=0
    for path in png:
        with Image.open(path)as im:
            carga+=((im.width+31)//32)*((im.height+31)//32)
    f.gr(destino/'encargo.json',dict(orden=encargo,modelo=f.MD,digest=f.DIG,entrada={p.name:f.sha(p)for p in png},inicio=f.fecha(),limite=600,archivos={p.name:f.sha(p)for p in Path(__file__).parent.glob('*.py')},programa=f.sha(Path(f.__file__)),activo=activo))
    evento('Leer planta y lámina de muebles',imagenes=len(png),estimacion_visual=carga,contexto=8192)
    try:
        l=f.llamada(f.ent,f.obj(ancho_mm=f.num(1,30000),fondo_mm=f.num(1,30000),acabados=f.seg['properties']['acabados']),'lectura',188,fin,True)
        sala=[l['ancho_mm'],l['fondo_mm']]
        campos=f.medir(png[0],*sala)
        sr=campos['recinto']
        med={v['nombre']:v['medida'] for v in f.get(f.a/'ficha-lamina.json')['dibujos']}
        inv={}
        evento('Medidas leídas por Qwen',mm=sala,huecos=len(sr['huecos']))
        desc=[(r,estimar(f.roles[r]),48,len(med),set())for r in f.FUNCIONES]
        lotes=list(agrupar(desc,8192,estimar(f.base)))
        def elegir(grupo,nombre,fallo=False):
            evento('Seleccionar productos',tareas=grupo,alternativas=len(med),reintento=fallo)
            prompt=f.contenido(grupo)
            if fallo:prompt+='\nRevisá el uso y elegí un producto distinto a '+', '.join(inv.values())
            try:
                res=f.llamada(prompt,f.encargo(8192,f.newseed,grupo)['format'],nombre,48*len(grupo),fin)
            except (KeyError,ValueError):res={}
            faltan=[]
            for r in grupo:
                if res.get(r) in ADECUADAS[r] and res[r] not in inv.values():inv[r]=res[r]
                else:faltan.append(r)
            if faltan:
                if fallo and len(grupo)==1:raise ValueError('Qwen no encontró una pieza apta para '+grupo[0])
                evento('Separar las elecciones rechazadas',pendientes=faltan,conservadas=list(inv))
                for r in faltan:elegir([r],nombre+'-'+r,True)
        for i,(grupo,motivo,n,bits) in enumerate(lotes):
            evento('Agrupación de catálogo',corte=motivo,tokens_estimados=n,bits=bits)
            elegir(grupo,'inventario' if i==0 else 'inventario'+str(i))
        inv={k:inv[k]for k in f.FUNCIONES}
        ap=f.local(inv,med)
        f.gr(destino/'inicio.json',dict(sala=sala,piezas=inv,paleta=l['acabados'],planta=campos,salientes=ap))
        lib=f.catalogos(sr,med,inv,ap)
        hist={};ofertas={};prev=[]
        for k in inv:
            pl=f.escoger(lib,prev,k)
            menu={code:[x[1]['respaldo'],x[1]['posicion'],x[1]['retiro_mm']]for code,x in pl.items()}
            evento('Ubicar '+inv[k],opciones=len(menu),comprometidas=len(prev),razon='Se recalculan las zonas de uso después de cada elección')
            if len(menu)==1:
                val=next(iter(menu))
                evento('Elección forzada por la geometría',pieza=k)
            else:
                msg=f.frase_uno('V',inv,sr,med,k,hist,{},'elegir',menu)
                val=f.llamada(msg,f.obj(codigo=f.enum(menu)),k,64,fin)['codigo']
            ofertas[k]=dict(oferta=menu,seleccion=val)
            hist[k]=pl[val][1];prev.append(pl[val])
            f.gr(destino/'ordenes.json',dict(ordenes=hist,ofertas=ofertas))
        evento('Construir el archivo 3D y verificar sus mallas')
        s=copy.deepcopy(sr)
        for h in s['huecos']:
            h.update(antepecho=1100 if h['tipo']=='ventana'else 0,alto=1200 if h['tipo']=='ventana'else 2350)
        orden=evaluar(s,hist,med)
        if not orden['apto_nominal']:raise ValueError('Algún módulo no supera el control nominal')
        mod=f.materializar(destino,orden,l['acabados'],s)
        m=f.medir_glb(destino/'cocina.glb')
        sys.path.insert(0,str(f.Y))
        from pasos import calcular
        p=calcular(s,orden['piezas'],m['cajas_mm'])
        ok=(m['separadas']==len(hist)*(len(hist)-1)//2 and p['unidos'] and set(p['atendibles'])==set(hist) and mod['sha']==f.sha(destino/'cocina.glb'))
        t=time.monotonic()-inicio
        doc=dict(estado='verificado' if ok and time.monotonic()<=fin else 'incompleto',total_s=t,modelo=mod,orden=orden,recinto=s,cruces_3d=m,paso=p,paleta=l['acabados'],consultas=len(list(destino.glob('*-salida.json'))),supuestos='Alturas de presentación. Control estático, sin barrer las puertas.')
        f.gr(destino/'resultado.json',doc)
        evento('Control final',estado=doc['estado'],segundos=round(t,2),libres=orden['libres'],pares_separados=m['separadas'],accesibles=len(p['atendibles']))
        if doc['estado']!='verificado':raise ValueError('El resultado no cumple todas las comprobaciones en el plazo')
        return doc
    finally:
        if not activo:f.soltar()

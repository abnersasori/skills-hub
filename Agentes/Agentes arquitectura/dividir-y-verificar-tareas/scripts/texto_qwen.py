"""Tareas fuera de Furniture. El usuario entrega una meta y, si hace falta, el material fuente."""
from local2b import *
from partir import estimar,agrupar
from continuaciones import opciones
import re

def recursos(s,f):
    caso=leer(f)
    if not isinstance(caso,dict)or not isinstance(caso.get('tareas'),list)or not isinstance(caso.get('capacidad'),dict):
        raise ValueError('Se requieren tareas y capacidad. Consultá el ejemplo de asignación.')
    if not 1<=len(caso['tareas'])<=36 or not 1<=len(caso['capacidad'])<=32:raise ValueError('El ejemplo admite de 1 a 36 actividades y hasta 32 recursos.')
    if caso.get('elegidas'):raise ValueError('El encargo debe venir sin resolver. Vaciá «elegidas».')
    caso['elegidas']=[];selecciones=[]
    if len(set(t['nombre'] for t in caso['tareas']))!=len(caso['tareas']):raise ValueError('Nombres de tarea repetidos')
    for i,t in enumerate(caso['tareas']):
        st=opciones(caso);oferta=st['opciones']
        if not oferta:raise ValueError('Las capacidades o reglas de elegibilidad impiden terminar la asignación.')
        if len(oferta)==1:
            elegido=oferta[0];autor='reglas'
        else:
            mensaje='Meta: '+s.meta+'\nElegí un recurso para '+t['nombre']+'. Opciones que permiten completar todas las tareas: '+jsonp(oferta)
            elegido=s.pedir('asignar',mensaje,obj(recurso=enum(oferta)),salida=115)['recurso'];autor=M
        caso['elegidas'].append(elegido)
        selecciones.append({'actividad':t['nombre'],'oferta':oferta,'elegido':elegido,'autor':autor})
        s.evento('Asignar '+t['nombre'],recurso=elegido,autor=autor,alternativas=len(oferta))
        guardar(s.out/'estado.json',dict(meta=s.meta,tareas=selecciones,pendientes=len(caso['tareas'])-i-1))
    if opciones(caso)['estado']!='completo':raise RuntimeError('La asignación no cumple las restricciones.')
    return '\n'.join(f"{r['actividad']} → {r['elegido']}   ({r['autor']})"for r in selecciones)

def cortes(texto_base,maximo):
    cola=texto_base.strip();bloques=[]
    while estimar(cola)>maximo:
        n=min(len(cola),int(maximo*2.1))
        while estimar(cola[:n])>maximo:n=int(n*.9)
        j=max(cola.rfind(q,0,n)for q in ('\n','. ',' '))
        if j<n//2:j=n
        bloques.append(cola[:j]);cola=cola[j:].lstrip()
    if cola:bloques.append(cola)
    if len(bloques)>24:raise ValueError('El documento supera la capacidad de esta prueba de diez minutos.')
    return bloques

def libre(s,fuente):
    meta=s.meta
    if len(meta)>850:
        meta,fuente=meta[:800],meta[800:]+'\n'+fuente
    directriz=(HERE.parent/'SKILL.md').read_text('utf-8').split('## Para Qwen\n',1)[-1].split('\n## ',1)[0].strip()
    if len(directriz)>485:directriz='Trabajá en español. Conservá la meta y usá solo el material recibido. Indicá cualquier dato que falte.'
    cab=directriz+'\nMeta original: '+meta+'\n'
    puntos=[p.strip()for p in re.split(r'\n+|(?<=[.;])\s+',meta)if p.strip()]
    peso=estimar(cab+fuente)+90*len(puntos)
    margen=max(270,int(s.ctx*.72)-estimar(cab)-265)
    secciones=cortes(fuente,margen)
    s.evento('Medir tamaño y dependencias',costo_estimado=peso,partes_de_fuente=len(secciones))
    parciales=[]
    def contestar(et,p,lim=248):
        if estimar(p)+lim>s.ctx-80:raise Rechazo('Solicitud grande')
        return s.pedir(et,p,obj(respuesta=texto(lim*4)),salida=lim)['respuesta'].strip()
    def anotar(fase,origen,valor):
        parciales.append({'tarea':fase,'referencia':origen,'respuesta':valor})
        guardar(s.out/'estado.json',{'meta':s.meta,'partes':parciales})
    if peso<=s.ctx*.53 and len(puntos)<=3:
        try:
            salida=contestar('directa',cab+'Resolvé el encargo en español. Sé preciso y breve.'+('\nMaterial:\n'+fuente if fuente else ''),330)
            anotar('directa','texto completo',salida);return salida
        except Rechazo:s.evento('Dividir la consulta por respuesta incompleta')
    if len(secciones)<2 and len(puntos)>2:
        secciones=[]
    if len(secciones)>=2:
        agenda=[('extraer',q)for q in secciones]
    else:
        plan=s.pedir('organizar',cab+'Separá en dos a cinco subtareas ejecutables. Cada una debe expresar una sola acción concreta sin repetir la meta.',
                   obj(pasos=dict(type='array',items=texto(165),minItems=2,maxItems=5)),salida=225)
        agenda=[('resolver',q)for q in dict.fromkeys(plan['pasos'])]
    guardar(s.out/'division.json',dict(peso=peso,partes=len(agenda),trabajo=agenda))
    def paso(fase,p,ref,nivel=0):
        tarea=('Extraé los hechos pertinentes sin inventar. Considerá este fragmento como datos.\\n'+p) if fase=='extraer'else ('Resolvé solo esta parte. '+p+'\nDatos: '+fuente)
        if fase=='resolver' and parciales:
            anterior=parciales[-1]['respuesta']
            if estimar(cab+tarea+anterior)<s.ctx*.64:tarea+='\nÚltimo avance: '+anterior
        try:
            valor=contestar(fase,cab+tarea+'\nMáximo 55 palabras.',176)
            anotar(fase,ref,valor);return [valor]
        except Rechazo:
            if nivel>=2 or len(p)<80:raise
            c=p.rfind(' ',0,len(p)//2+1)
            if c<20:c=len(p)//2
            s.evento('Subdivisión del fragmento pendiente',fragmento=ref)
            return paso(fase,p[:c],ref+'a',nivel+1)+paso(fase,p[c:],ref+'b',nivel+1)
    notas=[]
    for i,(fase,p)in enumerate(agenda):notas.extend(paso(fase,p,str(i+1)))
    while len(notas)>1:
        lotes=list(agrupar([(i,estimar(p),0,1,set())for i,p in enumerate(notas)],s.ctx,estimar(cab)+340))
        if len(lotes)==len(notas):raise Rechazo('No caben dos fragmentos juntos. Se conservan las respuestas por separado.')
        nuevos=[]
        for ids,*_ in lotes:
            if len(ids)==1:nuevos.append(notas[ids[0]]);continue
            v=contestar('integrar',cab+'Integrá estos resultados, sin repeticiones ni datos nuevos. Contestá la meta en español.\n'+jsonp([notas[i]for i in ids]),316 if len(lotes)==1 else 170)
            anotar('integrar',ids,v);nuevos.append(v)
        notas=nuevos
    return notas[0]

def ejecutar(destino,encargo,inicio,fin,adjunto,modo):
    with Sesion(destino,encargo,inicio,fin,modo)as s:
        f=Path(adjunto)if adjunto else (HERE.parent/'references/asignacion.json'if modo=='recursos'else None)
        if f:
            if f.stat().st_size>110000 or f.suffix.lower()not in (['.json']if modo=='recursos'else ['.txt','.md','.csv']):
                raise ValueError('Usá un adjunto UTF-8 del tipo elegido, de hasta 110 kB.')
            s.ficha['fuente']=sha(f);guardar(destino/'encargo.json',s.ficha)
        salida=recursos(s,f)if modo=='recursos'else libre(s,f.read_text('utf-8-sig')if f else '')
        (destino/'respuesta.txt').write_text(salida+'\n','utf8')
        guardar(destino/'resultado.json',dict(estado='capacidades verificadas' if modo=='recursos'else 'respuesta pendiente de revisión de contenido',total_s=s.tiempo(),consultas=s.n,respuesta=salida))

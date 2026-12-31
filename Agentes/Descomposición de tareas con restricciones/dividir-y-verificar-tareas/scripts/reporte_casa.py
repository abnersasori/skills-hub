"""Ficha local de una ejecución. Todas las cifras se leen de los archivos del caso."""
import json,sys,html,hashlib
from pathlib import Path
from local2b import leer,sha
def publicar(dest,documental=False):
    dest=Path(dest)
    enc=leer(dest/'encargo.json');res=leer(dest/'resultado.json')
    his=leer(dest/'estado.json')['historial']
    aud=leer(dest/'auditoria.json')
    if sha(dest/'modelo.glb')!=res['modelo']['huella']:raise ValueError('La entrega ha cambiado.')
    controles=leer(dest/'lectura.json')
    llamadas=[]
    for ff in sorted(dest.glob('*-entrada.json')):
        inp=leer(ff);out=leer(ff.with_name(ff.name.replace('-entrada','-salida')))
        foto=inp.get('png',{}).get('nombre')
        if foto and (Path(foto).name!=foto or sha(dest/foto)!=inp['png']['sha256']):raise ValueError('Imagen ajena a esta decisión.')
        llamadas.append(dict(id=ff.name[:-13],sol=ff.name,resp=ff.name.replace('-entrada','-salida'),pregunta=inp['messages'][0]['content'],salida=out['message']['content'],foto=foto,t=round(out['segundos'],1),uso=out['prompt_eval_count']+out['eval_count']))
    data=dict(encargo=enc['orden'],modelo=enc['modelo'],ctx=enc['num_ctx'],plano=controles['vanos'],r=res,aprobado=aud['aprobado'],giros=aud['programa']['muestras_puerta_mueble'],rutas=sum(aud['accesos']['ambientes'].values()),llamadas=llamadas,decisiones=[{k:z[k] for k in ('zona','autor','codigo','grupo','aceptado','corte')}for z in his])
    if documental:
        f=leer(dest/'documental.json')
        data.update(video=f['titulo']+'.mp4',capitulos=[[round(float(c['start_time'])),c['tags']['title']]for c in f['chapters']],
                    control=leer(dest.parent/'MismoPedido/medicion.json'),sueltas=leer(dest.parent/'MismoPedido/UnaRespuesta/medicion.json'),
                    variante='../DesdeHub/20261231-063108-923825/modelo.glb')
    plantilla=(Path(__file__).resolve().parents[1]/'assets/vivienda.html').read_text('utf8')
    if enc.get('modo')=='turnos':
        plantilla=plantilla.replace('Casa Fresno · Del plano a la escena','Casa por turnos · Qwen local')
        reglas=aud.get('condiciones_pedido',[])
        filas=[]
        for reg in reglas:
            tipo=reg['tipo']
            accion={'proyeccion_en_ventana':'junto a la ventana','centro_en_ventana':'bajo la ventana','frente':'frente a '+reg.get('b',''),'pared':'en la pared '+reg.get('pared','')}.get(tipo,tipo)
            filas.append('<li>'+html.escape(reg['a'].replace('_',' ')+' '+accion)+' · '+('cumple'if reg['cumple']else 'pendiente')+'</li>')
        directas=[a for a in his if len(a.get('oferta',[]))>1 and a['autor']==enc['modelo']]
        primera=sum(a['codigo']==list(a['oferta'])[0]for a in directas)
        detalle='<section><small>Información de los turnos</small><h2>Qué decidió cada parte</h2><p>Qwen eligió la primera coordenada en '+str(primera)+' de '+str(len(directas))+' consultas con alternativas. El programa fijó el retiro perpendicular, descartó posiciones incompatibles y generó la malla.</p><p>'+str(res.get('forzadas',0))+' posiciones con una sola opción. '+str(res.get('rechazos',0))+' propuestas rechazadas.</p>'
        if (dest/'division.json').exists():
            pasos=leer(dest/'division.json')
            dos=[v for v in pasos if v['separado'] and 'codigo' in v]
            candidatas=sum(any(len(c)==1 for c in v['opciones']) for v in pasos)
            detalle=detalle.replace('Qwen eligió la primera coordenada en','La posición final coincidió con la primera coordenada del menú original en')
            detalle+='<h3>Cómo dividió el trabajo</h3><p>Qwen separó la pared y el porcentaje en '+str(len(dos))+' de '+str(candidatas)+' propuestas con esa posibilidad. La posición de cada paso queda registrada antes de construir el modelo. <a href="division.json">Ver decisiones</a></p>'
            if dos:
                detalle+='<ul>'+''.join('<li>'+html.escape(v['grupo'].replace('_',' ').capitalize()+' · pared '+v['eleccion']+', luego '+v['porcentaje']+' % · consultas '+str(v['inicio'])+' y '+str(v['fin']))+'</li>' for v in dos)+'</ul>'
        detalle+=('<h3>Relaciones comprobadas por el programa</h3><ul>'+''.join(filas)+'</ul>' if filas else '<p>No se reconocieron relaciones explícitas en la orden. Verificá las preferencias que no quedaron registradas.</p>')
        detalle+='<p>Las demás preferencias se envían al modelo y no se comprueban automáticamente.</p></section>'
        plantilla=plantilla.replace('<section id="sesion">',detalle+'<section id="sesion">')
        plantilla=plantilla.replace('Bloques del programa','Propuestas registradas')
        if not (dest/'descomposicion.json').exists():
            plantilla=plantilla.replace('<a href="descomposicion.json">Bloques</a>','')
        if (dest/'condiciones.json').is_file():
            plantilla=plantilla.replace('<a href="plan.json">Tiempos</a>','<a href="condiciones.json">Condiciones</a><a href="plan.json">Tiempos</a>')
    (dest/'resultado.html').write_text(plantilla.replace('@@DATOS@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c').replace('>',r'\u003e')),'utf8')
if __name__=='__main__':publicar(sys.argv[1], '--documental'in sys.argv)

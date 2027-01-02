"""Prueba de aceptación de la skill. Ejecutar con python -I -B scripts/ensayo.py. Solo lecturas."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import anatomia as m, recorrido as t
import math, json
from copy import deepcopy
def comprobar(ok,causa):
    if not ok:raise ValueError(causa)
def error_esperado(f,etiqueta):
    try:f()
    except ValueError:return etiqueta
    raise ValueError('Faltó detectar el defecto en '+etiqueta)
def pruebas(archivos=True):
    base=m.BASE
    cuenta=0
    if archivos:
        sellos=m.leer(base/'assets/control.json')
        for k,h in sellos.items():
            p=(base/k).resolve()
            comprobar(p.is_relative_to(base.resolve()) and p.is_file() and m.sha(p)==h,'Falta o cambió el archivo '+k)
            cuenta+=1
    d=m.leer(base/'assets/anatomia.json')
    a=m.revisar(d)
    pruebas=[]
    for titulo in ['lado cambiado','cámara reflejada','origen flotante','coronaria antes de la lesión','rama desconectada','pulso inmóvil','malla 1081 desplazada','empalme superior movido']:
        z=dict(d)
        if titulo=='malla 1081 desplazada':
            z['piezas']=dict(d['piezas']);z['piezas']['1081']=deepcopy(d['piezas']['1081'])
            for punto in z['piezas']['1081']['vert']:punto[0]+=8.
        if titulo=='empalme superior movido':
            z['salida_alta']=list(d['salida_alta']);z['salida_alta'][0]+=1.
        if titulo=='lado cambiado':
            z['piezas']=dict(d['piezas'])
            z['piezas']['893'],z['piezas']['884']=z['piezas']['884'],z['piezas']['893']
        if titulo=='cámara reflejada':
            z['camaras']=deepcopy(d['camaras']);z['camaras']['frente']['giro']=72.
        if titulo=='origen flotante':
            z['alta']=deepcopy(d['alta']);z['alta'][0][0]+=1
        if titulo=='coronaria antes de la lesión':z['union_da']=4.
        if titulo=='rama desconectada':
            z['subclavia']=deepcopy(d['subclavia'])
            for pt in z['subclavia']:pt[1]-=1.5
        if titulo=='pulso inmóvil':
            z['da']=deepcopy(d['da'])
            for pt in z['da']:pt[2]=[0.,0.,0.]
        pruebas.append(error_esperado(lambda:m.revisar(z),titulo))
    e1=m.estado(d,.20,0.,1.);e2=m.estado(d,.85,0.,1.)
    comprobar(e1['empalme']==e2['empalme'] and e1['entrada']==e2['entrada'],'La entrada o el empalme se mueve.')
    comprobar(abs(math.dist(e1['punta'],e2['punta'])*10-1.92926)<.00002,'Excursión distal distinta del patrón.')
    base_t=t.leer()
    validacion=t.verificar(base_t)
    for marca,esperada in [('10:41','bypass borde 12'),('16:10.042','bypass pared 14'),('21:39.333','bypass pared 22')]:
        comprobar(t.resolver(base_t,'completa',t.a_ms(marca))['comando_de_la_frase']==esperada,marca)
    for marca in ['18:02','20:30','21:48']:
        nueva=t.resolver(base_t,'completa',t.a_ms(marca))
        corta=t.resolver(base_t,'pared',t.a_ms(nueva['tiempo_del_cuadro']))
        comprobar(corta['cuadro_equivalente']==nueva['cuadro'],'No se conserva el cuadro.')
    for ns in [0,1,20,21]:
        vial=base_t['vistas'][ns]
        comprobar(t.resolver(base_t,'pared',t.ms(vial['pared']))['vista']['n']==ns+1,'Escena sin recuperar.')
    for mala in ('-1:02','01:60','02:01:62','5','00:03.1234','00:13:7'):
        pruebas.append(error_esperado(lambda:t.a_ms(mala),'formato '+mala))
    pruebas.append(error_esperado(lambda:t.resolver(base_t,'pared',300750),'fin exacto de la clase'))
    base_t['vistas'][21]['completa']-=1
    pruebas.append(error_esperado(lambda:t.verificar(base_t),'un cuadro de desfase'))
    return {'archivos_por_huella':cuenta,'triangulos':a['triangulos'],'estados':a['estados_comprobados'],'estaciones':a['estaciones_contrastadas'],
            'vistas':validacion['vistas'],'subtitulos':validacion['subtitulos'],'defectos_detectados':pruebas}
if __name__=='__main__':
    try:print(json.dumps(pruebas(),ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError,IndexError)as e:raise SystemExit('Revisar · '+str(e))

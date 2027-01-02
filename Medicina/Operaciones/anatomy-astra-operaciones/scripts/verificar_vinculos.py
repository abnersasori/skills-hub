"""Consultas de evidencia en el banco de investigación de Anatomy Astra.

Solo lectura, sin pesos de IA ni servicio en red. Python 3.9 o posterior.
"""
from pathlib import Path
import argparse,json,sqlite3,sys
ARCHIVO=Path(__file__).resolve().parents[1]/'assets/campo/laminas.sqlite3'
def abrir(ruta=ARCHIVO):
    db=sqlite3.connect(ruta.as_uri()+'?mode=ro&immutable=1',uri=True)
    db.row_factory=sqlite3.Row
    db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
    return db
TIPOS={
 'conexion':('nace_de','mantiene_origen_en','puente_distal_hacia'),
 'vecindad':('acompañada_por','cubierta_en_parte_por','puede_ocultar','en_relacion_con'),
 'caso':('otro_plano_del_mismo_caso','contraste_en_mismo_caso','misma_adquisicion','caso_documentado'),
 'contexto':('contexto_modelo',),
 'comparacion':('referencia_3d','comparar_con','comparar_superficie','otro_estudio_de_la_rama','misma_region_otra_persona','contrastar_campo','orientar_eco','situar_con_temperatura'),
 'instrumento':('obtenida_con',),
}
def verificar(db,modo,desde,hasta,estado='sin_especificar'):
    def enlaces(origen):
        return [dict(r)for r in db.execute('SELECT * FROM arista WHERE desde=? ORDER BY verbo,hasta',(origen,))]
    def fin(veredicto,razon,links,pregunta=''):
        return dict(consulta=modo,desde=desde,hasta=hasta,estado=estado,resultado=veredicto,explicacion=razon,
                    evidencia=links,siguiente_pregunta=pregunta)
    candidatos=[row for row in enlaces(desde) if row['hasta']==hasta]
    if modo=='caso':
        # La comparación de identidad es simétrica. Se conserva la dirección
        # de la arista original en la evidencia. Las conexiones no se invierten.
        simetricas=('otro_plano_del_mismo_caso','contraste_en_mismo_caso','misma_adquisicion','caso_documentado','otro_estudio_de_la_rama','misma_region_otra_persona')
        candidatos.extend(row for row in enlaces(hasta)if row['hasta']==desde and row['verbo'] in simetricas)
        # Dos derivados del mismo estudio admiten el cruce. Exigir dos aristas explícitas.
        def fuentes(obj):
            return {r['desde']:dict(r)for r in db.execute("SELECT * FROM arista WHERE verbo='misma_adquisicion' AND hasta=?",(obj,))}
        x,y=fuentes(desde),fuentes(hasta)
        ambas=sorted(set(x)&set(y))
        if len(ambas)==1 and desde!=hasta:
            k=ambas[0]
            return fin('respaldado','Derivados de una misma adquisición. Revisar marcos y unidades antes de superponer.',[x[k],y[k]])
        if (x and y and not ambas)or any(r['verbo'] in ('otro_estudio_de_la_rama','misma_region_otra_persona') for r in candidatos):
            return fin('estudios_distintos','Se permite comparar la anatomía. No se autoriza copiar coordenadas de un estudio al otro.',[*x.values(),*y.values(),*candidatos],
                       '¿Existe una imagen del mismo estudio con su transformación espacial?')
    filtrados=[r for r in candidatos if r['verbo'] in TIPOS[modo]]
    validos=[r for r in filtrados if r['verbo']!='puente_distal_hacia' or estado=='despues']
    if validos:
        razon=validos[0]['condicion']
        if modo=='comparacion':razon+=' · Se puede comparar la anatomía. El vínculo no acredita identidad de la persona ni registro 3D.'
        if modo=='contexto':razon+=' · Es un vecino del modelo. Puede estar oculto o ausente de la foto.'
        if modo=='caso':razon+=' · La identidad del caso no implica registro espacial entre vistas.'
        if modo=='conexion':razon+=' · Describe una relación anatómica dirigida. No permite deducir el caudal.'
        return fin('respaldado',razon,validos)
    if filtrados:
        return fin('condicion_no_cumplida','El enlace distal del ejemplo requiere una unión ya realizada.',filtrados,'¿En qué momento del caso estamos?')
    return fin('sin_respaldo','No hay evidencia suficiente de ese tipo y en esa dirección. Esto no demuestra ausencia.',candidatos,
               '¿Qué referencia establece el lado, la identidad, el momento y el tipo de relación que faltan?')
def encargo(db,equipo):
    row=db.execute('SELECT datos FROM tarea WHERE id=?',(equipo,)).fetchone()
    if row is None:raise ValueError('Identificador de equipo desconocido')
    datos=json.loads(row[0])
    datos['fuentes_con_enlace']=[dict(r)for r in db.execute("""SELECT L.id,L.titulo,L.pagina,A.condicion FROM arista A JOIN lectura L
        ON A.hasta='lectura:'||L.id WHERE A.desde=? AND A.verbo IN ('documentarse_en','contrastar_con') ORDER BY L.id""",('tarea:'+equipo,))]
    datos['figuras_con_enlace']=[dict(r)for r in db.execute("""SELECT L.id,L.titulo,O.pagina,O.licencia FROM arista A JOIN lamina L
        ON A.hasta='lamina:'||L.id JOIN origen O ON O.id=L.id WHERE A.desde=? AND A.verbo='examinar' ORDER BY L.id""",('tarea:'+equipo,))]
    # La tarea base queda visible y la colección ampliada coincide con los enlaces.
    for tipo,campo in [('laminas','figuras_con_enlace'),('lecturas','fuentes_con_enlace')]:
        base=datos[tipo]
        claves={q['id']for q in datos[campo]}
        if not set(base)<=claves:raise ValueError('Tarea sin respaldo en la base de datos')
        datos[tipo+'_base']=list(base)
        datos[tipo+'_complementarias']=sorted(claves-set(base))
        datos[tipo]=list(base)+datos[tipo+'_complementarias']
    return datos
def comprobar(db):
    casos=[
        ('conexion','pieza:893','pieza:1291','antes','respaldado'),
        ('conexion','pieza:893','pieza:1081','sin_especificar','condicion_no_cumplida'),
        ('conexion','pieza:893','pieza:1081','antes','condicion_no_cumplida'),
        ('conexion','pieza:893','pieza:1081','despues','respaldado'),
        ('conexion','pieza:1081','pieza:893','despues','sin_respaldo'),
        ('vecindad','pieza:893','campo:vena_toracica_izq','antes','respaldado'),
        ('vecindad','pieza:893','pieza:1368','antes','sin_respaldo'),
        ('conexion','pieza:893','campo:vena_toracica_izq','antes','sin_respaldo'),
        ('caso','lamina:ex02','lamina:ex03','despues','respaldado'),
        ('caso','lamina:ex02','lamina:ex04','despues','sin_respaldo'),
        ('caso','pieza:1081','angio:7','antes','estudios_distintos'),
        ('caso','angio:7','pieza:1081','antes','estudios_distintos'),
        ('caso','angio:329/mascara','angio:329/eje','sin_especificar','respaldado'),
        ('caso','angio:648/mascara','angio:7/eje','sin_especificar','estudios_distintos'),
        ('comparacion','campo:3','lamina:ex03','despues','respaldado'),
        ('instrumento','lamina:ex02','lamina:ex01','despues','respaldado'),
    ]
    hay4d=db.execute("SELECT 1 FROM lamina WHERE id='tc08'").fetchone()
    if hay4d:
        casos.extend([
            ('caso','lamina:tc08/angiografia','lamina:tc08/campo','sin_especificar','respaldado'),
            ('caso','lamina:tc08/volumen','lamina:tc08/angiografia','sin_especificar','respaldado'),
            ('caso','lamina:tc08','campo:3','sin_especificar','estudios_distintos'),
            ('caso','campo:3','lamina:tc08','sin_especificar','estudios_distintos'),
            ('caso','lamina:tc08','angio:7','sin_especificar','estudios_distintos'),
            ('caso','lamina:tc05/volumen','lamina:tc08/volumen','sin_especificar','sin_respaldo'),
            ('caso','lamina:tc08','lamina:ex02','sin_especificar','sin_respaldo'),
            ('caso','lamina:tc05','lamina:tc06','sin_especificar','sin_respaldo'),
            ('comparacion','lamina:tc08','campo:2','sin_especificar','respaldado')])
        for zona in ('angiografia','volumen','campo'):
            n='lamina:tc08/'+zona
            casos.extend([('caso',n,'caso:wang_2025_9','sin_especificar','respaldado'),
                          ('caso','caso:wang_2025_9',n,'sin_especificar','respaldado')])
        casos.append(('caso','lamina:tc05/volumen','caso:wang_2025_9','sin_especificar','sin_respaldo'))
    if hay4d:
        casos.extend([
            ('comparacion','lamina:tc08','pieza:1081','sin_especificar','respaldado'),
            ('comparacion','lamina:to01','pieza:893','sin_especificar','respaldado'),
            ('comparacion','lamina:to01','pieza:884','sin_especificar','sin_respaldo'),
            ('contexto','lamina:to01','pieza:884','sin_especificar','respaldado'),
            ('contexto','lamina:tc08','pieza:893','sin_especificar','respaldado'),
            ('caso','lamina:tc08','pieza:1081','sin_especificar','sin_respaldo')])
    tests=[]
    for modo,a,b,e,resp in casos:
        resultado=verificar(db,modo,a,b,e)
        if resultado['resultado']!=resp:raise ValueError((a,b,resp,resultado))
        tests.append(resultado)
    pares=list(db.execute("SELECT desde,hasta FROM arista WHERE verbo IN ('otro_estudio_de_la_rama','misma_region_otra_persona')"))
    for a,b in pares:
        for desde,hasta in [(a,b),(b,a)]:
            if verificar(db,'caso',desde,hasta)['resultado']!='estudios_distintos':raise ValueError(('identidad asimétrica',desde,hasta))
    trabajos=[encargo(db,x) for x in 'ABCDEFGIV']
    if sum(len(i['fuentes_con_enlace'])for i in trabajos)<35:raise ValueError('Fuentes de investigación incompletas')
    return dict(pruebas=len(tests),comparaciones_bidireccionales=len(pares)*2,equipos=len(trabajos),casos=tests)
def main():
    parser=argparse.ArgumentParser(description='Consulta de evidencia del atlas y sus estudios asociados.')
    opcion=parser.add_mutually_exclusive_group()
    opcion.add_argument('--equipo',choices=list('ABCDEFGIV'))
    opcion.add_argument('--relacion',choices=sorted(TIPOS))
    parser.add_argument('--estado',choices=['antes','despues','sin_especificar'],default='sin_especificar')
    parser.add_argument('nodos',nargs='*')
    a=parser.parse_args()
    db=abrir()
    try:
        if a.equipo:obj=encargo(db,a.equipo)
        elif a.relacion and len(a.nodos)==2:obj=verificar(db,a.relacion,*a.nodos,a.estado)
        elif a.relacion or a.nodos:parser.error('Indicá una relación y dos nodos.')
        else:obj=comprobar(db)
        print(json.dumps(obj,ensure_ascii=False,indent=2))
    finally:db.close()
if __name__=='__main__':main()

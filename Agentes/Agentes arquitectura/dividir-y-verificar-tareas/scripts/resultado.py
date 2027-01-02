"""Publica una vista de inspección usando la malla construida en esta ejecución."""
from pathlib import Path
import json,hashlib,html,base64,zlib,struct,sys,os

def leer(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def publicar(dest):
    r=leer(dest/'resultado.json')
    if 'modelo' not in r or not (dest/'cocina.glb').exists():return
    src=dest/'cocina.glb'
    b=src.read_bytes()
    if hashlib.sha256(b).hexdigest()!=r['modelo']['sha']:raise ValueError('El GLB cambió')
    end=20+int.from_bytes(b[12:16],'little')
    gl=json.loads(b[20:end]);binario=bytearray()
    def valores(n):
        a=gl['accessors'][n]
        v=gl['bufferViews'][a['bufferView']]
        if v.get('byteStride') or a['componentType'] not in (5126,5125):raise ValueError('Atributos incompatibles')
        inicio=end+8+v.get('byteOffset',0)+a.get('byteOffset',0)
        num=a['count']*(3 if a['type']=='VEC3' else 1)
        i=len(binario)
        binario.extend(b[inicio:inicio+4*num])
        return [i,num]
    nodos=[]
    for it in gl['nodes']:
        if 'mesh' not in it:continue
        for m in gl['meshes'][it['mesh']]['primitives']:
            mat=gl['materials'][m['material']]
            pb=mat['pbrMetallicRoughness']
            nodos.append([it['extras']['grupo'],mat['name'],pb.get('baseColorFactor',[1]*4),pb.get('metallicFactor',0),pb.get('roughnessFactor',1),valores(m['attributes']['POSITION']),valores(m['attributes']['NORMAL']),valores(m['indices'])])
    secciones=leer(dest/'plan.json')
    llamadas=sorted(dest.glob('*-salida.json'),key=lambda p:p.stat().st_mtime)
    tiempos=[(p.name[:-12],leer(p)['segundos']) for p in llamadas]
    data=dict(nodos=nodos,b=base64.b64encode(zlib.compress(binario)).decode('ascii'),paso=r['paso'],piezas=r['orden']['piezas'],sala=r['recinto'])
    motor=Path.home()/'Documents/Codex/2026-12-26/tu/outputs/Transferencia/Furniture/Fresno local/visor/three.min.js'
    filas=''.join('<tr><td>'+html.escape(k.capitalize())+'</td><td>'+f'{v:.1f} s'+'</td></tr>'for k,v in tiempos)
    def etiq(p):
        return html.escape(p['pieza'])+' · '+{'N':'norte','O':'oeste','E':'este','S':'sur'}[p['respaldo']]
    tarjetas=''.join('<button data-k="'+k+'">'+etiq(p)+'</button>' for k,p in data['piezas'].items())
    t=r['total_s'];c=r['cruces_3d'];info=leer(dest/'encargo.json')
    estado='Verificación estática superada' if r['estado']=='verificado'else 'Revisión pendiente'
    pantalla=(Path(__file__).parent.parent/'assets/inspeccion.html').read_text('utf-8')
    for k,v in dict(tiempo=f'{int(t//60)} min {t%60:.1f} s',libres=r['orden']['libres'],accesos=len(r['paso']['atendibles']),pares=c['separadas'],cantidad=len(llamadas),piezas=r['modelo']['piezas'],triangulos=f"{r['modelo']['triangulos']:,}".replace(',',' '),arch=html.escape(os.path.relpath(motor,dest).replace(os.sep,'/')),estado=estado,filas=filas,tarjetas=tarjetas,entrada=html.escape(info['orden']),contenido=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')).items():
        pantalla=pantalla.replace('@@'+k+'@@',str(v))
    (dest/'resultado.html').write_text(pantalla,encoding='utf8')
if __name__=='__main__':publicar(Path(sys.argv[1]))

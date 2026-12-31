"""Consulta de la referencia aprobada y control de entregas. Funciona sin abrir el CAD."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import math
import subprocess
import sys

base = Path(__file__).resolve().parent.parent
fuente = base / "references" / "casa-7.json"

def exigir(ok, motivo):
    if not ok:
        raise ValueError(motivo)

def cargar():
    return json.loads(fuente.read_text(encoding="utf-8"))

def firma(v):
    return sha256(json.dumps(v,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def ruta(bloque):
    """Expandir cambios de campos de primer nivel, sin ejecutar instrucciones."""
    anterior = {}
    for serie in bloque['cambios']:
        numero, poner, quitar = serie
        exigir(isinstance(numero,int) and numero>0, "Duración de tramo inválida")
        anterior = {k:v for k,v in anterior.items() if k not in quitar}
        anterior.update(poner)
        for _ in range(numero):
            yield dict(anterior)

def comprobar(libro):
    reloj = 0
    claves = set()
    for plano in libro['tomas']:
        clave = plano['toma']
        exigir(clave not in claves and plano['inicio']==reloj, "Orden de capítulos incorrecto")
        claves.add(clave)
        cuadros = list(ruta(plano))
        exigir(len(cuadros)==plano['cantidad'] and firma(cuadros)==plano['firma'], "Ruta distinta en "+clave)
        for c in cuadros:
            exigir('medir_vista' not in c and c.keys()<={'t','cam','paralelo','mates'}, "La referencia contiene una orden externa")
            exigir(0<=c['t']<=1 and len(c['cam'])==7 and all(map(math.isfinite,c['cam'])), "Cámara inválida")
            exigir((c['paralelo']['ancho'], c['paralelo']['alto'])==tuple(libro['resolucion']), "Ventana de otra proporción")
            for i,x in c.get('mates',[])+c['paralelo'].get('antes',[]):
                exigir(str(i) in libro['piezas'] and math.isfinite(x), "Herraje sin identidad")
        for punto in plano['lecturas']:
            exigir(reloj<=punto['cuadro']<reloj+len(cuadros), "Lectura fuera de su capítulo")
            exigir(punto['piezas_en_escena']>=punto['piezas_en_pantalla']>0, "Pérdida de piezas del modelo")
            for o in punto.get('ordenes',[]):
                exigir(abs(o['pedido']-o['medido'])<.0001, "El mecanismo no llegó a la consigna")
        reloj += len(cuadros)
    exigir(reloj==libro['cuadros'] and len(claves)==22, "Referencia incompleta")
    alertas=[p for t in libro['tomas'] for p in t['lecturas'] if p['aviso']]
    exigir(len(alertas)==3 and all(p['toma']=='cruce' and '47.50' in p['aviso'] and 'retenida'in p for p in alertas), "Falta la prueba de bloqueo")
    exigir(sum(len(t['lecturas'])for t in libro['tomas'])==88, "Faltan mediciones")
    return reloj

def video(path, libro, aprobado=False):
    exigir(path.is_file(), "No se encontró el MP4 solicitado")
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    def ejecutar(*cmd):
        return subprocess.check_output(cmd,creationflags=flags)
    ff=json.loads(ejecutar("ffprobe","-v","error","-print_format","json","-show_streams","-show_chapters","-show_format",str(path.resolve())))
    pistas={k:next((v for v in ff['streams'] if v['codec_type']==k),{}) for k in ['video','audio','subtitle']}
    v=pistas['video']
    exigir(v.get('codec_name')=='h264' and v['width']>=1920 and v['height']>=1080, "Revisar códec o resolución")
    exigir(pistas['audio'].get('codec_name')=='aac' and pistas['subtitle'].get('codec_name')=='mov_text', "Falta la voz o los subtítulos")
    dur=float(v['duration'])
    exigir(abs(dur-float(pistas['audio']['duration']))<.08, "Revisar el final del audio")
    fin=0.
    for c in ff['chapters']:
        exigir(abs(float(c['start_time'])-fin)<.05 and float(c['end_time'])>fin, "Hay capítulos fuera de secuencia")
        fin=float(c['end_time'])
    exigir(abs(fin-dur)<.05, "Los capítulos no cubren la película")
    if aprobado:
        h=sha256()
        with path.open('rb')as f:
            for bloque in iter(lambda:f.read(2**20),b''):
                h.update(bloque)
        exigir(h.hexdigest()==libro['sha256'],"El archivo difiere del video aprobado de Casa 7")
        exigir(int(v['nb_frames'])==libro['cuadros'] and len(ff['chapters'])==len(libro['tomas']),"Se perdió parte del recorrido")
        for cap,t in zip(ff['chapters'],libro['tomas']):
            exigir(abs(float(cap['start_time'])-t['inicio']/libro['fps'])<.002, "El inicio no coincide con la cámara")
    for pos in [.35,dur/2,max(.35,dur-.44)]:
        control=ejecutar("ffmpeg","-v","error","-nostdin","-threads","1","-ss",str(pos),"-i",str(path.resolve()),
                         "-an","-frames:v","1","-filter_threads","1","-vf","scale=160:90","-pix_fmt","gray","-f","rawvideo","pipe:1")
        exigir(len(control)==14400 and max(control)-min(control)>24,"Revisar imagen vacía en "+str(pos))
    print(f"Video legible de {dur:.3f} s con {len(ff['chapters'])} capítulos, audio y subtítulos.")
    if aprobado:
        print("Coincide con el archivo aprobado de Casa 7.")

def principal():
    if sys.stdout.encoding.lower() not in ('utf-8','utf8'):
        sys.stdout.reconfigure(encoding='utf-8')
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--toma', help="Clave del capítulo")
    cli.add_argument('--cuadro', type=int, help="Cuadro local del capítulo, desde cero")
    cli.add_argument('--emitir', action='store_true', help="Enviar las posiciones del capítulo como JSON por línea")
    cli.add_argument('--video', type=Path, help="Leer un MP4 sin modificarlo")
    cli.add_argument('--aprobado',action='store_true',help="Exigir la firma de Casa 7")
    args=cli.parse_args()
    if (args.emitir or args.cuadro is not None) and not args.toma:
        cli.error('Seleccioná una toma')
    if args.aprobado and not args.video:
        cli.error('Indicá el archivo de video')
    if args.video and args.toma:
        cli.error('Consultá la toma y el archivo por separado')
    libro=cargar()
    cantidad=comprobar(libro)
    if args.video:
        video(args.video,libro,args.aprobado)
        return
    if args.toma:
        t=next((z for z in libro['tomas'] if z['toma']==args.toma),None)
        if not t:
            cli.error("Usá una clave de la lista de tomas")
        if args.cuadro is not None:
            exigir(0<=args.cuadro<t['cantidad'],"Cuadro fuera de la toma")
            print(json.dumps(list(ruta(t))[args.cuadro],ensure_ascii=False,indent=2))
        elif args.emitir:
            for c in ruta(t):
                print(json.dumps(c,separators=(',',':'),ensure_ascii=False))
        else:
            print(json.dumps({k:v for k,v in t.items()if k not in ('cambios','firma')},ensure_ascii=False,indent=2))
        return
    print(f"Casa 7 · {len(libro['tomas'])} capítulos · {cantidad} cuadros · {libro['fps']} fps")
    for t in libro['tomas']:
        m,s=divmod(t['inicio']/libro['fps'],60)
        print(f"{int(m):02d}:{s:05.2f}   {t['toma']:14} {t['titulo']}")
if __name__=='__main__':
    principal()

"""Una sola orden al modelo local. No ejecuta texto generado."""
from pathlib import Path
import sys,os,time,json,datetime,argparse
os.environ.update(PYTHONDONTWRITEBYTECODE="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",OMP_NUM_THREADS="2")
sys.dont_write_bytecode=True
def main():
    inicio=time.monotonic()
    parser=argparse.ArgumentParser()
    parser.add_argument('encargo',nargs='?')
    parser.add_argument('--destino',type=Path)
    parser.add_argument('--entrada',action='store_true')
    parser.add_argument('--adjunto',type=Path)
    parser.add_argument('--parametros',type=Path,help='Receta JSON opcional para el modo grafo')
    parser.add_argument('--modo',choices=['auto','vivienda','turnos','flexible','pomodoro','grafo','cliente','cocina','texto','recursos'],default='auto')
    a=parser.parse_args()
    pet=json.load(sys.stdin)if a.entrada else vars(a)
    dest=a.destino or Path.home()/'Documents/Skills Hub/Resultados Qwen'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    dest.mkdir(exist_ok=False,parents=True)
    print('Destino',dest,flush=True)
    try:
        encargo=(pet.get('encargo')or'').strip()
        if not encargo:raise ValueError('Falta el encargo.')
        adjunto=pet.get('adjunto')
        modo=pet.get('modo','auto')
        if modo=='auto':
            q=encargo.lower()
            if any(word in q for word in ('tiradores','frentes de','pared de la estufa','estufa contra','estufa en la pared','estufa sobre el muro'))and ('fresno' in q or (adjunto and str(adjunto).lower().endswith('.png'))):modo='cliente'
            elif (adjunto and str(adjunto).lower().endswith('.png'))or ('fresno'in q and any(n in q for n in ['casa','vivienda','completa'])):modo='vivienda'
            elif 'fresno'in q and 'cocina'in q:modo='cocina'
            elif adjunto and str(adjunto).lower().endswith('.json'):modo='recursos'
            else:modo='texto'
        if modo in ('turnos','flexible','pomodoro','grafo'):
            from por_turnos import ejecutar
            opciones={}
            if modo=='flexible':
                from division_local import Flexible
                opciones['sesion']=Flexible
            if modo=='grafo':
                from functools import partial
                from parametrico import Parametrico
                receta=pet.get('parametros')
                if isinstance(receta,Path):
                    if receta.stat().st_size>16384:raise ValueError('Se esperaba una receta de parámetros pequeña.')
                    receta=json.loads(receta.read_text('utf-8-sig'))
                opciones['sesion']=partial(Parametrico,ajustes=receta)
            if modo=='pomodoro':
                from pomodoro import Pomodoro
                opciones['sesion']=Pomodoro
            ejecutar(dest,encargo,inicio,inicio+600,adjunto,**opciones)
            from reporte_casa import publicar
            publicar(dest)
        elif modo in ('vivienda','cliente'):
            from casa_qwen import ejecutar
            ejecutar(dest,encargo,inicio,inicio+600,adjunto,cliente=modo=='cliente')
            from reporte_casa import publicar
            publicar(dest)
        elif modo=='cocina':
            from cocina_qwen import ejecutar
            if adjunto:raise ValueError('La réplica controlada requiere las dos láminas de Fresno. Usá el modo vivienda para otra planta compatible.')
            ejecutar(dest,encargo,inicio,inicio+600)
            from resultado import publicar
            publicar(dest)
        elif modo in ('recursos','texto'):
            from texto_qwen import ejecutar
            ejecutar(dest,encargo,inicio,inicio+600,adjunto,modo)
        else:raise ValueError('Modo de trabajo desconocido.')
    except Exception as e:
        (dest/'incidencia.json').write_text(json.dumps(dict(error=str(e),tipo=type(e).__name__,segundos=time.monotonic()-inicio),ensure_ascii=False),'utf8')
        print('FALLO',type(e).__name__,str(e),flush=True)
        raise
if __name__=='__main__':main()

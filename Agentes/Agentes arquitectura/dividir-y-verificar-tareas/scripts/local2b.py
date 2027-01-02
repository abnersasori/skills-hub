"""Ollama en loopback. Todas las salidas son datos. Una sesión por encargo."""
from pathlib import Path
import json,time,base64,hashlib,urllib.request,urllib.error,datetime,os
M='qwen3.5:2b'
HERE=Path(__file__).resolve().parent
PAQUETE=HERE.parent
PORTATIL=(PAQUETE/'kit.json').is_file()
PUERTO=11434
if PORTATIL:
    # Sin retorno a la instalación personal. El paquete debe bastarse a sí mismo.
    RAIZ=PAQUETE/'datos'
    LIB=PAQUETE/'biblioteca'
    os.environ['FURNITURE_DESIGN_HOME']=str(PAQUETE/'insumos')
    PUERTO=int(os.environ.get('QWEN_PUERTO_LOCAL','11434'))
    if not 1024<=PUERTO<=65535:raise ValueError('Puerto local fuera de rango')
else:
    RAIZ=Path.home()/'Documents/Codex/2026-12-26/tu/outputs/Transferencia/Furniture/Fresno local'
    LIB=Path.home()/'Documents/Biblioteca de materiales'
FUENTE=RAIZ/'sin-planificacion'
def jsonp(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def ahora():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(s):
    if isinstance(s,Path):
        with s.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
    return hashlib.sha256((s if isinstance(s,bytes) else jsonp(s).encode())).hexdigest()
def leer(p):return json.loads(Path(p).read_text('utf-8-sig'))
def guardar(p,obj):
    f=Path(p);q=f.with_name(f.name+'.actualizando')
    q.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),'utf8')
    q.replace(f)
def obj(**kw):return dict(type='object',required=list(kw),properties=kw,additionalProperties=False)
def enum(valores):
    if not valores:raise ValueError('Sin opciones admisibles')
    return dict(type='string',enum=list(valores))
def texto(t=400):return dict(type='string',minLength=1,maxLength=t)
def validar(x,e):
    if e['type']=='object':
        return type(x)==dict and set(x)==set(e['properties'])and all(validar(x[k],t) for k,t in e['properties'].items())
    if e['type']=='string':
        return type(x)==str and bool(x.strip())and ('enum'not in e or x in e['enum'])and len(x)<=e.get('maxLength',10000)
    if e['type']=='integer':
        return type(x)==int and e['minimum']<=x<=e['maximum']
    if e['type']=='array':
        return type(x)==list and e.get('minItems',0)<=len(x)<=e.get('maxItems',64) and all(validar(i,e['items'])for i in x)
    return False
class Local(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*_):raise RuntimeError('Solo se permite Ollama local.')
def api(ruta,objeto=None,lim=10):
    if ruta not in ('tags','ps','generate','chat'):raise ValueError(ruta)
    url=f'http://127.0.0.1:{PUERTO}/api/'+ruta
    req=urllib.request.Request(url,data=None if objeto is None else jsonp(objeto).encode('utf8'),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}),Local()).open(req,timeout=lim)as t:
            if t.url!=url:raise RuntimeError('Destino incorrecto.')
            return json.loads(t.read())
    except urllib.error.HTTPError as e:raise RuntimeError('Ollama local · '+e.read(380).decode('utf8','replace'))from e
    except urllib.error.URLError as e:raise RuntimeError(f'No hay respuesta de Ollama local en 127.0.0.1:{PUERTO}.')from e
class Rechazo(ValueError):pass
class Sesion:
    def __init__(self,dest,meta,inicio,fin,modo,ctx=2048):
        self.out=dest;self.inicio=inicio;self.fin=fin;self.meta=meta;self.ctx=ctx;self.n=0;self.eventos=[]
        instalado=next((m for m in api('tags')['models'] if m['name']==M),None)
        if not instalado:raise RuntimeError('Instalá qwen3.5:2b en Ollama para este perfil.')
        if PORTATIL and leer(PAQUETE/'kit.json')['digest']!=instalado['digest']:
            raise RuntimeError('El modelo activo difiere de la versión verificada del paquete.')
        self.activo=any(m['digest']==instalado['digest'] for m in api('ps')['models'])
        self.ficha=dict(orden=meta,modo=modo,fecha=ahora(),modelo=M,digest=instalado['digest'],parametros=instalado['details']['parameter_size'],num_ctx=ctx,segundos_limite=round(fin-inicio),modelo_ya_cargado=self.activo,
            skill=sha(HERE.parent/'SKILL.md'),software={x.name:sha(x)for x in HERE.glob('*.py')})
        guardar(dest/'encargo.json',self.ficha)
    def tiempo(self):return round(time.monotonic()-self.inicio,4)
    def evento(self,accion,**otros):
        r=dict(t=self.tiempo(),accion=accion,**otros);self.eventos.append(r)
        guardar(self.out/'plan.json',self.eventos);print(jsonp(r),flush=True)
    def pedir(self,nombre,pregunta,esquema,imagen=None,salida=88,semilla=9181):
        if self.n>=60:raise RuntimeError('Se alcanzó el límite de consultas. Revisá los pasos guardados.')
        restante=self.fin-time.monotonic()
        if restante<1.5:raise TimeoutError('Tiempo agotado. El avance permanece en estado.json.')
        self.n+=1
        msg=dict(role='user',content=pregunta)
        data=dict(model=M,stream=False,think=False,keep_alive='90s',options=dict(num_ctx=self.ctx,num_predict=salida,num_gpu=0,num_thread=4,temperature=.15,seed=semilla,top_p=.9,presence_penalty=0.,repeat_penalty=1.),format=esquema,messages=[msg])
        tag=f'{self.n:02}-{nombre}'
        peticion=json.loads(jsonp(data))
        if imagen:
            raw=imagen.read_bytes()
            msg['images']=[base64.b64encode(raw).decode('ascii')]
            peticion['png']=dict(nombre=imagen.name,sha256=sha(raw))
        peticion['solicitud_sha256']=sha(data)
        guardar(self.out/(tag+'-entrada.json'),peticion)
        self.evento('Qwen · '+nombre,consulta=self.n,imagen=imagen.name if imagen else 'texto')
        now=time.monotonic();r=api('chat',data,restante)
        segundos=round(time.monotonic()-now,4)
        r.update(segundos=segundos,solicitud_sha256=peticion['solicitud_sha256'])
        guardar(self.out/(tag+'-salida.json'),r)
        if r.get('model')!=M:raise RuntimeError('Modelo diferente al solicitado')
        if time.monotonic()>self.fin:raise TimeoutError('Límite de tiempo alcanzado')
        if r.get('done_reason')!='stop' or r.get('prompt_eval_count',0)+r.get('eval_count',0)>=self.ctx:
            raise Rechazo('La respuesta no cabe en el presupuesto de contexto')
        try:x=json.loads(r['message']['content'])
        except (ValueError,KeyError)as e:raise Rechazo('Formato incompleto')from e
        if not validar(x,esquema):raise Rechazo('La elección está fuera del conjunto permitido')
        return x
    def __enter__(self):return self
    def __exit__(self,t,e,b):
        if not self.activo and self.n:
            try:api('generate',dict(model=M,keep_alive=0,stream=False),7)
            except Exception:pass

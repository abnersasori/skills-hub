"""Panel local para la skill de Agentes. Solo se inicia al pulsar Ejecutar."""
from __future__ import annotations
import datetime,json,os,sys,threading,time,queue,subprocess,tkinter as tk
import importlib.util
from functools import lru_cache
from pathlib import Path
from tkinter import filedialog,ttk
from tkinter.scrolledtext import ScrolledText

CARPETA='Agentes/Agentes arquitectura'
SKILL=Path(__file__).resolve().parent/CARPETA/'dividir-y-verificar-tareas'
RUN=SKILL/'scripts/qwen.py'
@lru_cache(maxsize=1)
def lector_de_criterios():
    codigo=SKILL/'scripts/lectura_pedido.py'
    spec=importlib.util.spec_from_file_location('criterios_vivienda_local',codigo)
    modulo=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.extraer
FRESNO='Diseñá en 3D la cocina de Fresno con la planta y los muebles de la lámina. Equipala para refrigerar, lavar, cocinar y guardar vajilla. Dejá acceso a los cuatro módulos, respetá los huecos y comprobá que no se crucen.'
CASA="Amueblá la casa completa de Fresno para una familia de cuatro personas a partir de la planta y la lámina de muebles. Mantené puertas y ventanas despejadas, integrá bajos, aéreos y encimera en la cocina y cuidá los pasos de 60 cm. Entregá la casa en 3D y verificá cada habitación."
POMODORO='Amueblá toda la casa. Priorizá la circulación, el escritorio junto a una ventana, el sofá frente al televisor y el fregadero bajo la ventana. Elegí la distribución y los materiales a tu gusto. Buscá un diseño propio y variado.'
FLEXIBLE='Amueblá la casa de Fresno. Elegí el orden de los muebles y si querés resolver cada posición en una o dos consultas. Quiero el escritorio junto a una ventana, el sofá frente al televisor y el fregadero bajo la ventana.'
TURNOS='Amueblá la casa completa de Fresno. Decidí el orden de los 18 grupos, ubicá uno por turno y cuidá la circulación.'
CLIENTE="Amueblá la casa completa de Fresno. En la cocina quiero la estufa en la pared este, frentes de nogal y tiradores de acero."
BASE=Path.home()/'Documents/Skills Hub/Resultados Qwen'
BG='#0e1117';PANEL='#161b26';CARD='#1f2939';LINE='#2c3a4e'
FG='#e6edf3';GRIS='#aab9cb';MENTA='#80e6cc';AZUL='#8ed6ff';ORO='#efc596'
class Panel:
    def __init__(self,app):
        self.app=app
        self.tab=tk.Frame(app.notebook,bg=BG,padx=16,pady=14)
        app.notebook.add(self.tab,text='   Qwen local   ')
        self.proc=None;self.cola=queue.Queue();self.adjunto=None;self.dest=None
        self.btns=[];self.finalizado=True;self.abortado=False
        def fila(bg=BG):
            w=tk.Frame(self.tab,bg=bg);w.pack(fill='x',pady=(0,9));return w
        def lbl(bar,text,fg=FG,size=10,bold=False):
            return tk.Label(bar,text=text,fg=fg,bg=bar['bg'],font=('Segoe UI Semibold'if bold else'Segoe UI',size),anchor='w',justify='left')
        def btn(bar,text,fn,fg=FG,bg=CARD,side='left'):
            b=app._mk_btn(bar,text,fn,bg=bg,fg=fg,padx=10,pady=6,font_size=9)
            b.pack(side=side,padx=(0,6));return b
        head=fila()
        lbl(head,'Qwen 3.5  ·  2B',MENTA,15,True).pack(side='left')
        self.tiempo=lbl(head,'00:00  /  10:00',AZUL,12,True);self.tiempo.pack(side='right')
        lbl(head,'Solo en esta PC     ',GRIS,9).pack(side='right')
        tipos=fila()
        lbl(tipos,'Encargo     ',FG,10,True).pack(side='left')
        for title,mode in [('Casa completa','vivienda'),('A tu gusto','cliente'),('Réplica de cocina','cocina'),('Asignar salas','recursos'),('Texto libre','texto'),('Por turnos','turnos'),('Qwen divide','flexible'),('Pomodoro','pomodoro'),('Grafo de diseño','grafo')]:
            if mode=='turnos':
                tipos=fila()
                lbl(tipos,'Por etapas     ',FG,10,True).pack(side='left')
            self.btns.append(btn(tipos,title,lambda m=mode:self.ejemplo(m),AZUL))
        self.leer_criterios=tk.BooleanVar(master=self.tab,value=False)
        self.lectura=tk.Frame(tipos,bg=BG)
        self.usar_texto=tk.Checkbutton(self.lectura,text='Respetar criterios del texto',variable=self.leer_criterios,
            font=('Segoe UI',9),bg=BG,fg=MENTA,selectcolor=CARD,activebackground=BG,activeforeground=FG,
            command=self.mostrar_criterios,highlightthickness=0)
        self.usar_texto.pack(side='left',padx=(0,5))
        self.previa=btn(self.lectura,'Ver lectura',self.mostrar_criterios,AZUL)
        self.ajustes=tk.Frame(self.tab,bg=BG)
        self.opciones={};self.receta={}
        for k,tit,op,an in [('prioridad','Prioridad',['equilibrio','circulación','luz natural','privacidad','alineación'],14),
                             ('paleta','Paleta',['libre','madera cálida','clara','contraste'],14),
                             ('luz','Luz',['día','tarde','noche'],9),('reserva','Reserva (s)',['60','90','120'],7)]:
            lbl(self.ajustes,tit+' ',GRIS,9).pack(side='left')
            v=ttk.Combobox(self.ajustes,values=['Qwen',*op],state='readonly',width=an)
            v.set('Qwen');v.pack(side='left',padx=(0,11));self.opciones[k]=v
        btn(self.ajustes,'Receta…',self.leer_receta,AZUL)
        self.input=ScrolledText(self.tab,bg=PANEL,fg=FG,insertbackground=FG,wrap='word',height=4,font=('Segoe UI',11),relief='flat',padx=12,pady=10,highlightthickness=1,highlightbackground=LINE,highlightcolor=MENTA)
        self.input.pack(fill='x',pady=(0,8))
        datos=fila()
        self.fuente=lbl(datos,'',GRIS,9);self.fuente.pack(side='left',fill='x',expand=True)
        self.btns.append(btn(datos,'Adjuntar…',self.adjuntar,AZUL,side='right'))
        self.btns.append(btn(datos,'Quitar',self.quitar,GRIS,side='right'))
        acciones=fila()
        self.lanzar=btn(acciones,'Ejecutar con Qwen',self.ejecutar,MENTA,'#134638')
        self.btns.append(self.lanzar)
        self.cancel=btn(acciones,'Detener',self.cancelar,ORO);self.cancel['state']='disabled'
        self.abrir=btn(acciones,'Ver resultado',self.ver,MENTA,side='right')
        self.ver_red=btn(acciones,'Ver grafo',self.abrir_grafo,MENTA,side='right')
        self.ver_red.pack_forget()
        self.folder=btn(acciones,'Archivos',self.archivos,GRIS,side='right')
        for b in [self.abrir,self.folder]:b['state']='disabled'
        self.status=lbl(fila(),'Listo para empezar',AZUL,10,True)
        self.status.pack(side='left',fill='x',expand=True)
        self.log=ScrolledText(self.tab,bg=PANEL,fg=FG,wrap='word',height=8,font=('Segoe UI',10),relief='flat',padx=13,pady=11,highlightthickness=1,highlightbackground=LINE)
        self.log.pack(fill='both',expand=True)
        for name,c in [('hora',AZUL),('ok',MENTA),('error',ORO)]:self.log.tag_configure(name,foreground=c)
        self.log.configure(state='disabled')
        self.ejemplo('pomodoro')
        if BASE.exists():
            prev=sorted([d for d in BASE.iterdir() if d.is_dir()and (d/'resultado.json').exists()],reverse=True)
            if prev:
                self.dest=prev[0];self.folder['state']='normal';self.abrir['state']='normal'
                self.escribir('Último resultado disponible en esta PC.','ok')
    def ejemplo(self,modo):
        if not self.finalizado:return
        self.input['state']='normal'
        self.modo=modo
        if hasattr(self,'ajustes'):
            self.receta={}
            self.lectura.pack_forget()
            self.leer_criterios.set(False)
            for v in self.opciones.values():v.set('Qwen')
            self.ajustes.pack_forget()
            self.ver_red.pack_forget()
            if modo=='grafo':
                self.lectura.pack(side='left',padx=(7,0))
                self.ajustes.pack(fill='x',pady=(0,9),before=self.input)
                self.ver_red.pack(side='right',padx=(0,6))
                self.ver_red['state']='normal' if self.dest and (self.dest/'grafo.html').exists() else 'disabled'
        tx={'grafo':POMODORO,'pomodoro':POMODORO,'flexible':FLEXIBLE,'turnos':TURNOS,'cliente':CLIENTE,'vivienda':CASA,'cocina':FRESNO,'recursos':'Asigná una sala por actividad. Preferí luz natural para la foto y respetá las capacidades.','texto':''}
        self.input.delete('1.0','end');self.input.insert('1.0',tx[modo])
        self.adjunto=None
        for i,tipo in enumerate(('vivienda','cliente','cocina','recursos','texto','turnos','flexible','pomodoro','grafo')):
            if i>=len(self.btns):break
            self.btns[i].configure(bg='#174b42'if modo==tipo else CARD,fg=MENTA if modo==tipo else AZUL)
        self.status['text']='Listo para empezar'
        self.tiempo['text']='00:00  /  10:00'
        self.fuente['text']={'grafo':'Grafo · Cargá una planta PNG o usá la planta de ejemplo','pomodoro':'Pomodoro · Adjuntá una planta compatible o usá Fresno · 10 min','flexible':'Fresno o plano PNG adjunto · Qwen decide si separa pared y porcentaje','turnos':'Fresno o plano PNG adjunto · una pieza por turno','cliente':'Fresno · elegí pared de la estufa, frentes y tiradores','vivienda':'PNG de Fresno y mobiliario de catálogo · ciclo visual activo','cocina':'Planta acotada de Fresno + lámina de 18 muebles','recursos':'Actividades y capacidad de cuatro salas · sin asignar','texto':'Pegá tu encargo o adjuntá un texto local en UTF-8.'}[modo]
        if self.finalizado:
            self.log.configure(state='normal');self.log.delete('1.0','end');self.log.configure(state='disabled')
            self.escribir({'grafo':'Qwen organiza la casa por ambientes y piezas. Podés fijar los valores de arriba o dejárselos al modelo. Receta importa los parámetros exportados por el organigrama. Abrí Ver grafo para examinar las tareas y cómo se reparte el tiempo.','pomodoro':'Qwen prepara un grafo, decide cuánto trabajo abordar y revisa cada bloque. Las pausas de revisión, los ocho acabados y el archivo 3D comparten los diez minutos. Si no termina, podés ver el último avance parcial.','flexible':'Qwen elige el orden. Para cada mueble puede decidir el punto completo o pedir primero una pared y dejar el porcentaje para otra consulta. El programa controla los giros, la circulación y las condiciones compatibles antes de aceptar la posición. Ver resultado muestra las consultas separadas y qué comprobó el motor.','turnos':'Qwen elige la primera pieza y propone una coordenada y la pieza siguiente en cada turno. El motor descarta interferencias, revisa las rutas y genera el GLB. El programa comprueba los pedidos compatibles como «sofá frente al televisor». Las posiciones se muestran sin ordenar por calidad. El resultado incluye entradas, respuestas y rechazos.','cliente':'Escribí un pedido afirmativo. Qwen interpreta la pared de la estufa, los frentes (nogal, roble o greige) y los tiradores (acero, latón o negro). El motor toma la primera distribución que cumple el pedido. La imagen se contrasta con la geometría. Si no hay una opción válida, se informa.','vivienda':'Qwen recibe la meta, la planta actualizada y las opciones que cumplen las reglas. El programa elige el tamaño de cada bloque y controla los recorridos. Usá la planta incluida o adjuntá un plano de siete zonas compatible.','cocina':'La skill calcula los bloques y comprueba el espacio para cada elección. Entrega el modelo GLB y un informe de accesos estáticos.','recursos':'La skill aparta las opciones que impedirían completar la asignación. Qwen elige entre las demás.','texto':'Qwen responde directamente a tareas cortas. Divide los documentos extensos o las solicitudes con varias partes antes de reunir los resultados.'}[modo])
        self.input['state']='disabled' if modo=='cocina' else 'normal'
        self.input.focus_set()
    def parametros_de_grafo(self,mensaje):
        # La lectura es optativa. Un valor explícito de formulario o receta siempre tiene prioridad.
        panel={**self.receta,**{k:v.get()for k,v in self.opciones.items()if v.get()!='Qwen'}}
        if not self.leer_criterios.get():return panel,'Lectura del texto desactivada. Qwen elige los criterios libres.'
        salida=lector_de_criterios()(mensaje)
        auto={k:v for k,v in salida['parametros'].items()if k not in panel}
        detalle=' · '.join(k+' = '+str(v) for k,v in auto.items()) or 'Sin campos adicionales.'
        if panel:detalle+='  |  Prevalece el panel o la receta en '+', '.join(panel)+'.'
        abiertos=[k for k in salida['ambiguos'] if k not in panel]
        if abiertos:detalle+='  |  Qwen resolverá las ambigüedades en '+', '.join(abiertos)+'.'
        return {**auto,**panel},'Lectura local · '+detalle
    def mostrar_criterios(self):
        if not self.finalizado or self.modo!='grafo':return
        try:
            _,texto=self.parametros_de_grafo(self.input.get('1.0','end').strip())
        except (OSError,ImportError,ValueError)as exc:
            self.escribir('No se pudo leer el pedido. '+str(exc),'error')
            return
        self.escribir(texto,'ok')
    def leer_receta(self):
        if not self.finalizado or self.modo!='grafo':return
        path=filedialog.askopenfilename(parent=self.tab,title='Abrir parámetros de diseño',filetypes=[('Parámetros','*.json')])
        if not path:return
        try:
            f=Path(path)
            if f.stat().st_size>16384:raise ValueError('Elegí el archivo de parámetros exportado por el grafo.')
            p=json.loads(f.read_text('utf-8-sig'))
            if not isinstance(p,dict) or set(p)-set(self.opciones)-{'foco','influencia','zonas'}:raise ValueError('Receta ajena al grafo.')
            for k,v in self.opciones.items():
                if str(p.get(k,'Qwen')) not in v['values']:raise ValueError('Valor inválido de '+k)
        except (OSError,ValueError)as exc:
            self.escribir(str(exc),'error');return
        self.receta={k:x for k,x in p.items()if k not in self.opciones}
        for k,v in self.opciones.items():v.set(str(p.get(k,'Qwen')))
        self.escribir('Receta cargada · '+f.name+' · Para restablecer, pulsá Grafo de diseño.','ok')
    def abrir_grafo(self):
        if self.dest and (self.dest/'grafo.html').is_file():
            os.startfile(str(self.dest/'grafo.html'))
    def adjuntar(self):
        res=filedialog.askopenfilename(parent=self.tab,title='Elegí una fuente local',filetypes=[('Plano, recursos o texto','*.png *.json *.txt *.md *.csv')])
        if not res:return
        p=Path(res);tipo={'.png':self.modo if self.modo in ('cliente','turnos','flexible','pomodoro','grafo') else 'vivienda','.json':'recursos'}.get(p.suffix.lower(),'texto')
        if tipo!=self.modo:self.ejemplo(tipo)
        self.adjunto=p
        self.fuente['text']=('Planta + catálogo  ·  'if tipo in ('vivienda','cliente','turnos','flexible','pomodoro','grafo')else'Fuente  ·  ')+p.name[:58]
        if tipo in ('vivienda','cliente','turnos','flexible','pomodoro','grafo')and self.input.get('1.0','end').strip()in (CASA,CLIENTE,TURNOS,FLEXIBLE,POMODORO):
            actual=self.input.get('1.0','end').strip()
            self.input.delete('1.0','end');self.input.insert('1.0',actual.replace('de Fresno','del plano adjunto'))
        elif tipo=='recursos':
            self.input.delete('1.0','end');self.input.insert('1.0','Asigná un recurso disponible a cada tarea sin exceder su capacidad.')
    def quitar(self):
        self.ejemplo(self.modo)
    def escribir(self,txt,tipo=''):
        self.log.configure(state='normal');self.log.insert('end',txt+'\n',tipo);self.log.see('end');self.log.configure(state='disabled')
    def ejecutar(self):
        if not self.finalizado:return
        mensaje=self.input.get('1.0','end').strip()
        if not mensaje:
            self.status['text']='Escribí el encargo antes de ejecutar.';return
        if not RUN.is_file() or RUN.resolve()!=RUN:
            self.status['text']='No se encontró la skill local de Qwen.';return
        self.dest=BASE/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        exe=Path(sys.executable).with_name('python.exe')
        self.abortado=False;self.result=None;self.parcial=False;self.abrir['text']='Ver resultado'
        solicitud={'encargo':mensaje,'modo':self.modo,'adjunto':str(self.adjunto)if self.adjunto else None}
        if self.modo=='grafo':
            try:solicitud['parametros'],resumen_lectura=self.parametros_de_grafo(mensaje)
            except (OSError,ImportError,ValueError)as exc:
                self.escribir('No se pudo leer el pedido. '+str(exc),'error')
                return
            self.ver_red['state']='disabled'
        self.inicio=time.monotonic()
        try:
            self.proc=subprocess.Popen([str(exe),'-B','-u',str(RUN),'--entrada','--destino',str(self.dest)],cwd=str(SKILL),env={**os.environ,'PYTHONIOENCODING':'utf-8','PYTHONDONTWRITEBYTECODE':'1'},creationflags=0x08000000,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
        except OSError as e:
            self.status['text']='No se pudo iniciar el proceso local.';self.escribir(str(e),'error');return
        self.finalizado=False
        self.usar_texto['state']=self.previa['state']='disabled'
        for v in self.opciones.values():v['state']='disabled'
        self.cancel['state']='normal'
        for b in self.btns+[self.abrir,self.folder,self.input]:b['state']='disabled'
        self.log.configure(state='normal');self.log.delete('1.0','end');self.log.configure(state='disabled')
        self.status['text']='Preparando el encargo en esta PC…'
        if self.modo=='grafo':self.escribir(resumen_lectura,'ok')
        def leer(p):
            try:
                try:
                    p.stdin.write(json.dumps(solicitud,ensure_ascii=False));p.stdin.close()
                except (BrokenPipeError,OSError):pass
                for l in p.stdout:self.cola.put(l.strip())
            finally:
                p.stdout.close();self.cola.put(p.wait())
        threading.Thread(target=leer,args=(self.proc,),daemon=True).start()
        self.tab.after(100,self.refrescar)
    def cancelar(self):
        if not self.finalizado and self.proc.poll() is None:
            self.abortado=True;self.proc.terminate();self.cancel['state']='disabled'
    def refrescar(self):
        dt=int(time.monotonic()-self.inicio)
        self.tiempo['text']=f'{dt//60:02}:{dt%60:02}  /  10:00'
        if self.modo=='grafo' and (self.dest/'grafo.html').is_file():self.ver_red['state']='normal'
        if dt>=(600 if self.modo in ('pomodoro','grafo') else 603) and self.proc.poll() is None:self.proc.terminate()
        while not self.cola.empty():
            dato=self.cola.get_nowait()
            if type(dato)is int:
                self.finalizado=True;self.cancel['state']='disabled'
                self.usar_texto['state']=self.previa['state']='normal'
                for v in self.opciones.values():v['state']='readonly'
                for x in self.btns+[self.input]:x['state']='normal'
                if self.modo=='cocina':self.input['state']='disabled'
                self.folder['state']='normal'if self.dest.is_dir()else'disabled'
                if dato==0 and (self.dest/'resultado.json').is_file():
                    doc=json.loads((self.dest/'resultado.json').read_text('utf8'))
                    self.abrir['state']='normal'
                    self.status['text']=f"Finalizado  ·  {doc['consultas']} consultas  ·  {doc['total_s']:.1f} s"
                    self.escribir(doc.get('respuesta') or 'Modelo 3D y comprobaciones disponibles.','ok')
                else:
                    self.status['text']='Se detuvo la ejecución.' if self.abortado else 'El encargo quedó sin completar.'
                    if self.modo in ('pomodoro','grafo') and (self.dest/'avance.png').is_file():
                        self.parcial=True;self.abrir.configure(text='Ver avance parcial',state='normal')
                        self.escribir('Avance parcial sin aprobación final. El estado y las consultas se conservan en Archivos.','error')
                    f=self.dest/'incidencia.json'
                    if f.exists():self.escribir(json.loads(f.read_text('utf8'))['error'],'error')
                return
            if not dato:continue
            try:r=json.loads(dato)
            except (ValueError,TypeError):
                if 'Error:'in dato or 'FALLO' in dato:self.escribir(dato[:360],'error')
                continue
            if not isinstance(r,dict) or 'accion' not in r:continue
            self.status['text']=r['accion']
            detalles='   ·   '.join(f'{k.replace("_"," ")} {v}' for k,v in r.items() if k not in ('accion','t','comprometidas','contexto','bits','estimacion_visual','tokens_estimados') and len(str(v))<90)
            self.escribir(f"{r['t']:5.1f} s    {r['accion']}"+('   ·   '+detalles if detalles else ''))
        self.tab.after(300,self.refrescar)
    def archivos(self):
        if self.dest and self.dest.is_dir():os.startfile(str(self.dest))
    def ver(self):
        if not self.dest:return
        if getattr(self,'parcial',False):
            os.startfile(str(self.dest/'avance.png'));return
        for file in ['resultado.html','respuesta.txt','resultado.json']:
            if (self.dest/file).is_file():
                os.startfile(str(self.dest/file));return

def mostrar(app):
    if not getattr(app,'panel_qwen',None):app.panel_qwen=Panel(app)
    app.notebook.select(app.panel_qwen.tab)

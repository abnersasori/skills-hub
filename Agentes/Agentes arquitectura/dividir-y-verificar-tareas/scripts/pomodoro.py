"""Bloques adaptativos de trabajo, pausas de revisión y memoria externa de la sesión local."""
import math
import time
from statistics import mean
from itertools import combinations
from local2b import Sesion, Rechazo, enum, obj, guardar, sha
from por_turnos import CAT, NOMBRES, paso_breve, choque, errores_ruta
from division_local import opciones
from grafo_tareas import planificar, LOTES
import criterios_pedido as cr

def pronostico(restante, faltan, duraciones, extras):
    # Estimaciones en segundos. Sirven al modelo como datos, nunca fuerzan un modo.
    coste = mean((list(duraciones) or [12])[-6:])
    adicional = mean((list(extras) or [max(5, coste * .60)])[-5:])
    reserva = 20 + len(LOTES) * coste + max(1, math.ceil(faltan / 6)) * 2 * coste
    fijo = reserva + faltan * coste
    dividido = fijo + faltan * adicional
    return dict(disponible_s=max(0, round(restante, 2)), grupos_pendientes=faltan,
                consulta_s=round(coste, 2), porcentaje_s=round(adicional, 2),
                reserva_s=round(reserva), directo_s=round(fijo), flexible_max_estimado_s=round(dividido),
                presion='alta' if restante < fijo else 'media' if restante < dividido else 'baja')

def relacion(motor, estado):
    salida = []
    for regla in motor.reglas:
        if not {regla[k] for k in ('a', 'b') if k in regla} <= estado.keys():
            salida.append(regla['a'] + ' pendiente')
        else:
            ok = cr.evaluar([regla], estado, motor.p, motor.huecos)[0]['cumple']
            salida.append(regla['a'] + (' cumple' if ok else ' en conflicto'))
    return ', '.join(salida) or 'sin requisitos literales'

def comprobar_objecion(motor, estado):
    """Contrasta una objeción con la planta actual sin buscar, proponer ni mover muebles."""
    hallazgos, pendientes, evaluadas = [], [], []
    def constatar(regla, piezas, **datos):
        hallazgos.append(dict(regla=regla, piezas=list(piezas),
                               cajas_mm={i:estado[i]['caja'][:] for i in piezas}, **datos))

    # Mismos controles que en la admisión. El agotamiento de una búsqueda acotada
    # de posiciones futuras no es evidencia contra lo que ya está en el plano.
    for k, z in estado.items():
        error=motor.fisico(z)
        if error:
            constatar('implantacion', [k], motivo=error, zona=z['zona'],
                      limites_mm=list(motor.p['zonas'][z['zona']]))
    for a,b in combinations(estado,2):
        za,zb=estado[a],estado[b]
        error=choque(za,{b:zb})
        if error:
            constatar('interferencia', [a,b], motivo=error,
                      frentes_mm=[list(za['frente']),list(zb['frente'])])
    for regla in motor.reglas:
        piezas=[regla[t] for t in ('a','b') if t in regla]
        if not set(piezas)<=estado.keys():
            pendientes.append(dict(regla))
            continue
        detalle=cr.evaluar([regla],estado,motor.p,motor.huecos)[0]
        evaluadas.append(detalle)
        if not detalle['cumple']:
            constatar('pedido', piezas, condicion=detalle,
                      poses={k:estado[k]['propuesta'][:] for k in piezas})
    inaccesibles=errores_ruta(motor.p,estado)
    for destino in inaccesibles:
        constatar('circulacion', [destino] if destino in estado else [],
                  destino=destino, radio_mm=300, sillas_recogidas=True)
    return dict(fuente='motor', poses_sha256=sha({k:estado[k]['propuesta'] for k in sorted(estado)}),
                grupos=len(estado), pares=math.comb(len(estado),2), evaluadas=evaluadas,
                pendientes=pendientes, inaccesibles=inaccesibles, hallazgos=hallazgos,
                demostrada=bool(hallazgos))

class Pomodoro(Sesion):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.estrategias, self.revisiones, self.desglose = [], [], []
        self.duraciones, self.extras, self.bloque = [], [], []
        self.agenda = None
        self.modo = self.contexto = None
        self.hasta = 0
        self.reflexion = 'Primer bloque'
        self.urgencia = False
        self.aviso = 'Planta leída.'
        self.ficha.update(perfil='pomodoro', estrategia='Qwen elige el orden, la estrategia, el contexto y el intervalo entre revisiones. El motor conserva el DAG y controla las restricciones.')
    def iniciar_grafo(self, motor, orden):
        self.guardar_avance(motor.p, {})
        self.agenda = planificar(self, motor, orden)
        return self.agenda.primero

    def guardar_avance(self, plano, estado):
        from vistas_qwen import resumen
        from PIL import Image, ImageDraw
        base=resumen(plano,estado,ancho=760)
        parcial=Image.new('RGB',(base.width,base.height+34),'#10373a')
        parcial.paste(base,(0,34))
        ImageDraw.Draw(parcial).text((12,7),f'AVANCE PARCIAL    /    {len(estado)} de {len(CAT)} grupos    /    Sin verificación final', fill='#ffffff',font_size=15)
        tmp=self.out/'avance.actualizando'
        parcial.save(tmp,format='PNG',compress_level=2)
        tmp.replace(self.out/'avance.png')

    def preparar_paso(self, motor, estado, k, aviso):
        self.aviso = aviso
        f = len(CAT)-len(estado)
        pre = pronostico(self.fin-time.monotonic(), f, self.duraciones, self.extras)
        if not self.reflexion:
            if self.urgencia or pre['presion'] != 'alta' or self.estrategias[-1]['prevision']['presion'] == 'alta':
                return
            self.urgencia = True
            self.reflexion = 'La previsión de tiempo superó el saldo por primera vez'
        anterior = self.modo
        modos = ['directo','flexible'] if len(self.estrategias)%2==0 else ['flexible','directo']
        periodos = [str(x) for x in (4,6,9) if x<f] + [str(min(9, f))]
        periodos = list(dict.fromkeys(periodos))
        msg = (f'Pedido: {self.meta}\nAdministrá tu próximo bloque. {self.reflexion}. '
               f'Método anterior: {anterior or "ninguno"}. Próximo: {k}. Faltan {f} muebles, cuatro consultas de acabados y verificar el 3D.\n'
               f'Tiempo real disponible: {pre["disponible_s"]:.0f} s. Con las revisiones y el cierre incluidos, estimamos:\n'
               f'directo = punto completo en una consulta por mueble, {pre["directo_s"]} s.\n'
               f'flexible = podés separar pared y porcentaje si es complejo, hasta unos {pre["flexible_max_estimado_s"]} s.\n'
               'Elegí un método que permita terminar a tiempo. Contexto local = solo el ambiente y la meta, global = sumar resumen de toda la casa. '
               'Elegí cuántos muebles hacer antes de parar a revisar: ' + ', '.join(periodos) + '.')
        try:
            d = self.pedir('estrategia', msg, obj(metodo=enum(modos), contexto=enum(['local','global']),
                         bloque=enum(periodos)), salida=60)
        except Rechazo as exc:
            raise ValueError('Qwen no eligió una estrategia válida') from exc
        self.modo, self.contexto = d['metodo'], d['contexto']
        self.hasta = len(self.bloque) + int(d['bloque'])
        cambio = anterior is not None and anterior != self.modo
        self.estrategias.append(dict(consulta=self.n, t=self.tiempo(), completados=len(estado),
             motivo_consulta=self.reflexion, prevision=pre, anterior=anterior, cambio=cambio, decision=d))
        guardar(self.out/'estrategia.json', self.estrategias)
        self.evento('Qwen cambió de estrategia' if cambio else 'Qwen planificó el bloque',
                    metodo=self.modo, contexto=self.contexto, revisar_en=d['bloque'], saldo_s=pre['disponible_s'])
        self.reflexion = ''

    def contexto_paso(self, k, estado, motor):
        extra = self.aviso
        if self.contexto == 'global':
            sitios = ' '.join(z['id']+'='+z['propuesta'][0]+str(z['util']) for z in estado.values())
            extra += ' Resumen de la casa: '+(sitios or 'vacía')+'. '+relacion(motor,estado)+'.'
        return extra

    def consultar_punto(self, k, pend, motor, estado, oferta, motivo, ajuste=False):
        antes = self.tiempo()
        paredes, acciones = opciones(oferta,len(estado)+1) if self.modo=='flexible' and not ajuste else ({},list(oferta))
        nota = self.contexto_paso(k, estado, motor) + (' '+motivo if motivo else '')
        msg = paso_breve(self.meta,k,pend,motor,estado,oferta,nota)
        if paredes:
            msg += '\nSi necesitás dividir, p puede ser solo la pared ('+', '.join(paredes)+'). Elegirás después el porcentaje.'
        msg += '\nAl final revisá tu propuesta frente al pedido. v=ok para seguir o v=cambiar para descartarla.'
        revision = ['ok','cambiar'] if len(oferta)>1 and not ajuste else ['ok']
        d = self.pedir(k+('-ajuste' if ajuste else ''),msg,obj(p=enum(acciones),s=enum(pend),v=enum(revision)),salida=64)
        self.duraciones.append(self.tiempo()-antes)
        elegida = d['p']
        paso = dict(grupo=k, siguiente=d['s'], inicio=self.n, eleccion=elegida, opciones=acciones,
                    puntos=list(oferta), separado=elegida in paredes, metodo=self.modo, contexto=self.contexto,
                    ajuste=ajuste, revision_opcional=len(revision)>1, revision=d['v'])
        self.desglose.append(paso)
        guardar(self.out/'division.json',self.desglose)
        if elegida in paredes:
            pts = [p[1:] for p in paredes[elegida]]
            antes = self.tiempo()
            breve = (f'Pedido: {self.meta}\nSolo {k}. Pared {elegida}. '
                     f'Porcentajes de {"izquierda a derecha" if elegida in "NS" else "arriba abajo"}: '+', '.join(pts)+
                     '. Elegí el porcentaje y revisá el punto final. v=ok para seguir o v=cambiar para descartarlo.')
            r = self.pedir(k+'-porcentaje',breve,obj(porcentaje=enum(pts),v=enum(revision)),salida=42)
            self.extras.append(self.tiempo()-antes)
            codigo = elegida+r['porcentaje']
            paso.update(porcentajes=pts, porcentaje=r['porcentaje'],revision_punto=r['v'])
            if r['v']=='cambiar': d['v']='cambiar'
        else:
            codigo = elegida
        if codigo not in oferta:raise Rechazo('Punto fuera del dominio recibido')
        paso.update(fin=self.n,codigo=codigo)
        guardar(self.out/'division.json',self.desglose)
        return dict(p=codigo,s=d['s'],v=d['v'],opcional=len(revision)>1)

    def elegir_paso(self, *a):
        return self.consultar_punto(*a)

    def revisar_bloque(self, motor, estado, historial, k):
        self.bloque.append(k)
        if len(self.bloque)<self.hasta and len(estado)<len(CAT):
            return None
        # La revisión es una consulta aislada: sin proponer posiciones ni elegir el próximo objeto.
        vigentes = {e['grupo'][0]:e for e in historial if e['aceptado'] and not e.get('retirado')}
        ya = {r['reabrir'] for r in self.revisiones if r['reabrir']}
        candidatos = [x for x in self.bloque if x not in ya and len(vigentes[x]['oferta'])>1 and
                      not any(x in self.agenda.etapas[j]['requiere'] for j in vigentes)]
        if len(ya)>=2:candidatos=[]
        decisiones = ['conservar'] + ['revisar_'+x for x in candidatos] + ['incompatible']
        resumen = []
        for zona in dict.fromkeys(z['zona'] for z in estado.values()):
            resumen.append(NOMBRES[zona]+': '+', '.join(z['id']+'='+z['propuesta'][0]+str(z['util']) for z in estado.values() if z['zona']==zona))
        msg = (f'Pedido: {self.meta}\nPausa. Revisá solamente, sin colocar nada. Bloque nuevo: '+', '.join(self.bloque)+
               '.\nEstado confirmado (pared y porcentaje):\n'+'\n'.join(resumen)+
               '\nEl motor comprobó accesos y choques locales. Relaciones: '+relacion(motor,estado)+
               '. ¿El bloque es compatible con lo anterior y con el pedido? Elegí conservar si es coherente, '
               'revisar una pieza si hay conflicto concreto o incompatible si no se puede resolver. '
               'Opciones: '+', '.join(decisiones)+'.')
        # Guardar por separado lo que dijo el modelo y lo que se aplicó.
        error_formato=None
        try:
            decision=self.pedir('revision',msg,obj(dictamen=enum(decisiones)),salida=44)['dictamen']
        except Rechazo as exc:
            # Una respuesta sin dictamen utilizable tampoco demuestra un conflicto.
            # Los límites de tiempo, los errores de transporte y la auditoría siguen vigentes.
            decision=None
            error_formato=str(exc)
        prueba=None
        if decision in ('incompatible',None):
            prueba=comprobar_objecion(motor,estado)
            efecto='detener' if prueba['demostrada'] else 'conservar'
        else:
            efecto=decision
        reabrir=efecto[8:] if efecto.startswith('revisar_') else None
        self.revisiones.append(dict(consulta=self.n,t=self.tiempo(),bloque=self.bloque[:],confirmados=list(estado),
                                    opciones=decisiones,dictamen=decision,reabrir=reabrir,efecto=efecto,
                                    evidencia=prueba,error_formato=error_formato))
        guardar(self.out/'revisiones.json',self.revisiones)
        self.evento('Revisión del bloque',decision=decision,efecto=efecto,grupos=len(self.bloque),
                    conflictos=len(prueba['hallazgos']) if prueba else None)
        if efecto=='detener':
            h=prueba['hallazgos'][0]
            afectados=', '.join(h['piezas']) or h.get('destino','')
            raise ValueError(f"Conflicto comprobado en {afectados} ({h['regla']}). Revisá revisiones.json.")
        self.bloque.clear()
        self.reflexion=('Última revisión de Qwen: '+(decision or 'sin dictamen válido')+
                        ('. El motor no encontró conflicto. Bloque conservado' if prueba else ''))
        return reabrir

    def acabados(self, doc):
        from acabados_qwen import preparar
        self.agenda.confirmar('auditoria')
        preparar(self, doc)

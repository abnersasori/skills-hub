"""El modelo puede fijar solo la pared y posponer la posición longitudinal.
Se conserva el mismo universo de puntos y la misma verificación de por_turnos.
El lector no interpreta ni puntúa las preferencias adicionales del cliente."""
from local2b import Sesion,enum,obj,guardar,Rechazo
from por_turnos import CAT,NOMBRES,datos_huecos,mostrar_posicion

def separar(oferta):
    paredes={}
    for p in oferta:
        if not p or p[0] not in 'NESO' or not p[1:].isdigit():
            raise ValueError('El desglose solo admite coordenadas locales sin correcciones')
        paredes.setdefault(p[0],[]).append(p)
    return {lado:cs for lado,cs in paredes.items()if len(cs)>1}

def opciones(oferta,numero):
    # La presentación de cada familia de acciones alterna, sin priorizar una.
    paredes=separar(oferta)
    lados=list(paredes);puntos=list(oferta)
    seq=(lados+puntos if numero%2 else puntos+lados)
    return paredes,seq

class Flexible(Sesion):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.desglose=[]
        self.ficha.update(desglose='Qwen puede confirmar el punto o reservar una pared para otra consulta. La búsqueda de reparación conserva su lista de puntos.')
    def elegir_paso(self,k,pend,motor,estado,oferta,motivo):
        n=CAT[k][-1];amb=motor.p['zonas'][n]
        paredes,acciones=opciones(oferta,len(estado)+1)
        puestas=', '.join(mostrar_posicion(z)for z in estado.values() if z['zona']==n)
        huecos=', '.join(datos_huecos(amb,motor.huecos[n]))
        pre=(f'Pedido: {self.meta}\nAhora solo {k}. {NOMBRES[n]}, {amb[2]} por {amb[3]} mm. '
             f'Ya puestos aquí: {puestas or "ninguno"}. {huecos}.\n')
        if motivo:pre+=motivo+'\n'
        msg=pre
        if paredes:
            por_pared='Para resolver en dos pasos elegí solo la pared: '+', '.join(paredes)+'. Después elegirás el porcentaje.\n'
            de_una='Para resolver ahora elegí un punto: '+' '.join(oferta)+'.\n'
            msg+='p = tu decisión. '+((por_pared+de_una)if acciones[0]in paredes else(de_una+por_pared))
        else:msg+='p = elegí un punto: '+' '.join(oferta)+'.\n'
        msg+='N/S desde la izquierda, E/O desde arriba. El número es un porcentaje. s = qué pieza sigue: '+', '.join(pend)+'.'
        d=self.pedir(k,msg,obj(p=enum(acciones),s=enum(pend)),salida=48)
        inicial=d['p']
        paso=dict(grupo=k,siguiente=d['s'],inicio=self.n,eleccion=inicial,opciones=acciones,
                  puntos=list(oferta),separado=inicial in paredes)
        self.desglose.append(paso)
        guardar(self.out/'division.json',self.desglose)
        if inicial in paredes:
            posibles=paredes[inicial]
            opciones_pct=[x[1:] for x in posibles]
            self.evento('Qwen separó la pared de la posición',pieza=k,pared=inicial,candidatas=len(posibles))
            breve=(f'Pedido: {self.meta}\nSolo {k}. Elegiste pared {inicial}. '
                   f'Posiciones en porcentaje de {"izquierda a derecha" if inicial in "NS" else "arriba abajo"}: '+', '.join(opciones_pct)+'. Elegí solo el porcentaje.')
            r=self.pedir(k+'-porcentaje',breve,obj(porcentaje=enum(opciones_pct)),salida=28)
            codigo=inicial+r['porcentaje']
            if codigo not in posibles:raise Rechazo('Porcentaje ajeno a la pared elegida.')
            paso.update(porcentajes=opciones_pct,porcentaje=r['porcentaje'])
        else:codigo=inicial
        if codigo not in oferta:raise Rechazo('Punto ajeno al dominio original.')
        paso.update(fin=self.n,codigo=codigo)
        guardar(self.out/'division.json',self.desglose)
        return dict(p=codigo,s=d['s'])

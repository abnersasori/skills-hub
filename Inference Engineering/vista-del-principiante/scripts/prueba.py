"""Separá una tarea sin solución, la guía de revisión y un posible retorno al grafo."""
import argparse
import json
import sys

RETOS = {
    'bypass': ('Seguí la pieza que aparece por la izquierda. ¿Qué podés averiguar de ella?',
               'Ahora mirala desde otro ángulo. Mostrá el recorrido en sentido contrario.'),
    'circuito': ('Mirá el panel y la instalación. ¿Qué podés afirmar de lo que está pasando?',
                 'Al mostrarte otro registro, ¿cambiarías tu respuesta? Mostrá por qué.'),
    'reservas': ('Contame qué pasó con el aviso de esta reserva. ¿Hasta dónde lo podés seguir?',
                 'Apareció otro registro. ¿Cambia lo que podés asegurar sobre este aviso?'),
}
NEUTRO = ('¿Qué está pasando? Mostrá en qué te basás.',
          'Al cambiar la vista o el ejemplo, ¿qué se conserva y qué cambia?')
DESTINOS = {
    'evidencia': 'graph-rag-sistemas',
    'vista': 'conexion-entre-sistemas-y-realidad-aumentada',
    'acceso': 'vista-del-principiante',
}
ESTADOS = {'respaldada', 'refutada', 'pendiente', 'conflicto'}
MAXIMO = 1024 * 1024

def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)

def texto(s):
    return isinstance(s, str) and s.strip() and len(s) <= 4096

def verificar(v):
    exigir(isinstance(v, dict) and v.get('contrato') == 'vista-de-sistema/1',
           'Se necesita un plan vista-de-sistema/1.')
    exigir(all(texto(v.get(c)) for c in
               ('caso','ambito','escenario','identidad','inicio','volver_a','pregunta','modo','comparar','representacion')),
           'Falta el contexto de la escena.')
    exigir(isinstance(v.get('vistas'), list) and 1 <= len(v['vistas']) <= 256, 'Faltan vistas o hay demasiadas.')
    vistos = {}
    for p in v['vistas']:
        exigir(isinstance(p,dict) and all(texto(p.get(k)) for k in ('id','contexto','control')),
               'Cada vista tiene que identificar el lugar y el control.')
        exigir(p['id'] not in vistos, 'La ubicación sería ambigua.')
        vistos[p['id']] = p
    for clave in ('pieza','senal'):
        r = v.get(clave)
        exigir(isinstance(r,dict) and texto(r.get('id')) and r['id'] in vistos and r.get('estado') in ESTADOS,
               'La conclusión no se pudo asociar a una vista.')
        exigir(vistos[r['id']].get('resultado') == r, 'La ficha y el plano se contradicen.')
    return vistos

def tarea(v):
    # La salida para el alumno procede de textos neutrales independientes.
    # Nunca interpolar los nombres de escena, estados ni respuestas del plan.
    inicio, variante = RETOS.get(v['caso'], NEUTRO)
    return dict(primero=inicio, pausa='Antes de continuar, ¿qué esperás ver y dónde lo comprobarías?',
                despues=variante, formato='Podés señalar, trazar o explicar. Si te falta algo, indicá qué mirarías.')

def preparar(v, modo='alumno', lugar=None, duda=None, tipo=None):
    planos = verificar(v)
    if modo == 'alumno':
        return tarea(v)
    origen = {k:v[k] for k in ('caso','ambito','escenario','identidad','inicio','volver_a')}
    base = dict(origen=origen, revision_de_la_escena='pendiente', comprension='pendiente')
    if modo == 'revision':
        return dict(**base, tarea=tarea(v), modo=v['modo'], comparacion=v['comparar'],
                    vistas=[{k:p[k] for k in ('id','contexto','control')}for p in planos.values()],
                    conocimiento={'pieza':v['pieza'],'senal':v['senal']}, limite=v['representacion'],
                    criterio='Señalá el primer salto. Contrastá la acción con el material y repetí la tarea desde otra vista.')
    exigir(modo == 'devolver' and tipo in DESTINOS, 'Elegí evidencia, vista o acceso.')
    exigir(lugar in planos, 'Elegí un id de la ficha de revisión.')
    exigir(texto(duda) and len(duda.strip()) <= 500 and all(c.isprintable() for c in duda),
           'Escribí la duda en una línea breve sin datos personales.')
    return dict(**base, contrato='duda-de-vista/1', estado='propuesta sin publicar',
                destino=DESTINOS[tipo], tipo=tipo, lugar=lugar, control=planos[lugar]['control'],
                duda=duda.strip(), pregunta_original=v['pregunta'], repetir=tarea(v))

def main():
    p = argparse.ArgumentParser(description='Lee un plan --vista en JSON por la entrada estándar. No guarda datos.')
    p.add_argument('--modo',choices=['alumno','revision','devolver'],default='alumno')
    p.add_argument('--tipo',choices=sorted(DESTINOS))
    p.add_argument('--lugar')
    p.add_argument('--duda')
    a=p.parse_args()
    if a.modo!='devolver' and any(x is not None for x in (a.tipo,a.duda,a.lugar)):
        p.error('Los datos del hallazgo solo corresponden al modo devolver.')
    raw=sys.stdin.buffer.read(MAXIMO+1)
    exigir(0<len(raw)<=MAXIMO,'Entrada ausente o superior a 1 MiB.')
    datos=json.loads(raw.decode('utf-8-sig'))
    print(json.dumps(preparar(datos,a.modo,a.lugar,a.duda,a.tipo),ensure_ascii=False,indent=2))

if __name__=='__main__':
    try:
        main()
    except (ValueError, TypeError, KeyError, RecursionError, OSError) as e:
        print('No se pudo preparar la prueba.',str(e),file=sys.stderr)
        sys.exit(2)


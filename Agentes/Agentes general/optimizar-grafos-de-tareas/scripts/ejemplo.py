"""Ejemplo de regresión. Operadores deterministas sin llamadas a IA."""
import sys
from pathlib import Path
from contextlib import nullcontext
import grafos as g
from informe import informe

def separar(entradas,p,x):
    serie=entradas[0]
    n=p['ancho']
    if type(n)is not int or n<1:raise ValueError('ancho')
    return [serie[i:i+n]for i in range(0,len(serie),n)]
def enlazar(entradas,p,x):
    filas=entradas[0]
    # Mantener una sola lectura de la ventana anterior es suficiente para las diferencias.
    return [[*filas[i-1][-1:],*f]if i else f for i,f in enumerate(filas)]
def detectar(entradas,p,x):
    total=0
    for fila in entradas[0]:
        total+=sum(abs(a-b)>=p['umbral'] for a,b in zip(fila,fila[1:]))
    return total
def evaluar(salida,c):
    verdad=c['valor']
    return dict(ok=verdad==salida,puntos=100 if verdad==salida else 0,observado=salida,esperado=verdad)
def grafo(ancho,memoria):
    nodos={'segmentos':g.ejemplo_nodo('partir',ancho=ancho)}
    dep='segmentos'
    if memoria:
        nodos['enlace']=g.ejemplo_nodo('frontera',[dep]);dep='enlace'
    nodos['conteo']=g.ejemplo_nodo('saltos',[dep],umbral=5)
    return {'id':'con_enlace'if memoria else 'ancho'+str(ancho),'nodos':nodos,'salida':'conteo'}
def caso(i,serie,valor):return dict(id='serie'+str(i),entrada=serie,valor=valor)

def main(ruta):
    dev=[caso(1,[11,12,11,17,17],1),caso(2,[2,2,7,7,0,0,5],3),caso(3,[14,11,12,14,14,15],0)]
    reserva=[caso(4,[9,8,9,4,5,6,14],2),caso(5,[-1,-1,-1,-7,-6,-6,-11,-11],2),
             caso(6,[4,12,12,6],2),caso(7,[2,4,7,11],0),caso(8,[3],0)]
    if ruta.exists():raise SystemExit('Usá una carpeta nueva para cada ejecución.')
    ops={'partir':separar,'saltos':detectar,'frontera':enlazar}
    motor=lambda m:nullcontext(None)
    h=g.registrar(ruta,'Contar saltos absolutos de al menos cinco unidades entre lecturas consecutivas.',
         grafo(3,False),dev,reserva,['python-sin-modelo'],dict(segundos=3,llamadas=0),5,'sensores-1',
         'Ensayar ancho dos y conservar la última lectura cuando se pierdan saltos entre bloques.')
    obs=g.desarrollar(ruta,h,dev,ops,evaluar,motor)
    filas=obs['python-sin-modelo']['ancho3']['filas']
    if any(not fila['correcto']for fila in filas):
        g.registrar_variante(ruta,h,grafo(2,False),'Evaluar otra anchura sin cambiar el detector.')
        g.registrar_variante(ruta,h,grafo(3,True),'Conservar el dato de frontera para contar un salto entre bloques.')
    cierre=g.congelar(ruta,h,dev,ops,evaluar,motor)
    final=g.confirmar(ruta,h,cierre,reserva,ops,evaluar,motor)
    if g.revisar(ruta)!=final:raise RuntimeError('Verificación inconsistente')
    informe(ruta)
    print(final['resultado'])
    print((ruta/'informe.html').resolve())
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Uso: python -B ejemplo.py carpeta-nueva')
    main(Path(sys.argv[1]))

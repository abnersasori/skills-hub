"""Memoria de un procedimiento. La preparación y la ejecución pueden estar en máquinas distintas."""
from __future__ import annotations
from pathlib import Path
import hashlib, math
from copy import deepcopy
import grafos as g

FORMATO="grafo-memoria/1"

def huella(archivo):
    h=hashlib.sha256()
    with Path(archivo).open('rb') as f:
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    return h.hexdigest()

class E5Local:
    """Adaptador opcional para multilingual-e5-small de 384 dimensiones en ONNX, sin red."""
    def __init__(self,directorio):
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        raiz=Path(directorio)
        modelos=list(raiz.glob('*.onnx'))
        g.exigir(len(modelos)==1,'Indicá una carpeta con un solo ONNX de multilingual-e5-small y su tokenizer.json')
        modelo=modelos[0]; vocab=raiz/'tokenizer.json'
        self.identidad=dict(modelo='multilingual-e5-small',pesos=huella(modelo),tokenizador=huella(vocab),
                            pooling='media-mascara-l2',dim=384,max_tokens=256,prefijos=['passage: ','query: '])
        op=ort.SessionOptions();op.intra_op_num_threads=2
        self.sesion=ort.InferenceSession(str(modelo),sess_options=op,providers=['CPUExecutionProvider'])
        self.tok=Tokenizer.from_file(str(vocab))
        self.tok.no_truncation()
        self.tok.enable_padding(pad_id=self.tok.token_to_id('<pad>'),pad_token='<pad>')
        self.np=np
    def __call__(self,textos,tipo):
        g.exigir(tipo in ('query','passage'),'Tipo de vector no admitido')
        np=self.np
        res=[]
        for pos in range(0,len(textos),6):
            lote=self.tok.encode_batch([tipo+': '+a for a in textos[pos:pos+6]])
            g.exigir(max(len(x.ids)for x in lote)<=self.identidad['max_tokens'],'Texto demasiado largo. Segmentá la ficha o consulta.')
            datos={k:np.asarray([getattr(t,attr)for t in lote],dtype=np.int64)
                   for k,attr in [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
            salidas=self.sesion.run(None,{t.name:datos[t.name] for t in self.sesion.get_inputs()})
            estado=next(v for v in salidas if v.ndim==3 and v.shape[2]==384)
            mask=datos['attention_mask'][:,:,None].astype(np.float32)
            v=(estado*mask).sum(axis=1)/np.maximum(mask.sum(axis=1),1)
            v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
            res.extend(v.tolist())
        return res

def comprobar_fichas(fichas,grafo):
    g.orden(grafo)
    g.exigir(isinstance(fichas,dict) and fichas and all(g.nombre(k) for k in fichas),'Fichas sin identificador válido')
    for k,x in fichas.items():
        g.exigir(isinstance(x,dict) and set(x)=={'texto','origen','rel','nodos'},'Campos de ficha incorrectos en '+k)
        for f in ('texto','origen'):
            g.exigir(isinstance(x[f],str) and x[f].strip(),'Falta '+f+' en '+k)
        for campo,permitidos in [('rel',fichas),('nodos',grafo['nodos'])]:
            vs=x[campo]
            g.exigir(isinstance(vs,list) and all(g.nombre(n) and n in permitidos for n in vs)
                     and len(vs)==len(set(vs)),'Enlace inválido en '+k)
        g.exigir(k not in x['rel'] and x['nodos'],'Revisá el alcance de '+k)

def revisar_vector(v,dim):
    g.exigir(type(dim)is int and dim>0 and isinstance(v,list) and len(v)==dim and
             all(type(x)in (float,int) and math.isfinite(x) for x in v)
             and abs(math.fsum(x*x for x in v)-1)<.001,'Vector inválido o sin normalizar')

def preparar(ruta,grafo,fichas,codificador):
    """Escribe una sola vez. Devolver la huella por un canal que el receptor controle."""
    comprobar_fichas(fichas,grafo)
    ids=sorted(fichas)
    lista=codificador([fichas[i]['texto'] for i in ids],'passage')
    g.exigir(len(lista)==len(ids),'El índice y el corpus tienen distinta longitud')
    for v in lista:revisar_vector(v,codificador.identidad['dim'])
    pack=dict(formato=FORMATO,dag=grafo,fichas=fichas,encoder=codificador.identidad,
              vectores=dict(zip(ids,lista)),base=g.firma(grafo),corpus=g.firma(fichas))
    g.guardar(ruta,pack)
    return g.firma(pack)

class Memoria:
    def __init__(self,ruta,esperada,codificador,operaciones=None):
        p=g.leer(ruta)
        g.exigir(p.get('formato')==FORMATO and g.firma(p)==esperada,'Paquete distinto del preparado')
        g.exigir(p['encoder']==codificador.identidad,'Se requiere el mismo codificador y tokenizador')
        g.exigir(p['base']==g.firma(p['dag']) and p['corpus']==g.firma(p['fichas']),'Cambió la base o el corpus')
        comprobar_fichas(p['fichas'],p['dag'])
        g.orden(p['dag'],operaciones)
        g.exigir(p['fichas'].keys()==p['vectores'].keys(),'Índice incompleto')
        for v in p['vectores'].values():revisar_vector(v,p['encoder']['dim'])
        self._p=p;self._encoder=codificador
    def grafo(self):
        return deepcopy(self._p['dag'])
    def buscar(self,nodo,consulta,k=4,vecinos=2,max_caracteres=1600):
        """Recupera candidatos por coseno y vecinos directos sólo dentro del alcance de ese nodo."""
        g.exigir(nodo in self._p['dag']['nodos'] and isinstance(consulta,str) and consulta.strip(),'Consulta o nodo incorrecto')
        g.exigir(type(k)is int and k>0 and type(vecinos)is int and vecinos>=0 and type(max_caracteres)is int and max_caracteres>0,'Presupuesto inválido')
        permitidos={i:t for i,t in self._p['fichas'].items() if nodo in t['nodos']}
        g.exigir(permitidos,'Este nodo no recibe fichas')
        q=self._encoder([consulta],'query')[0]
        revisar_vector(q,self._p['encoder']['dim'])
        scores={i:math.fsum(x*y for x,y in zip(q,self._p['vectores'][i])) for i in permitidos}
        ranking=sorted(permitidos,key=lambda i:(-scores[i],i))
        semillas=ranking[:k];hallados=[]
        def agregar(i,padre):
            item=dict(id=i,texto=permitidos[i]['texto'],origen=permitidos[i]['origen'],
                      coseno=round(scores[i],6),por=padre)
            if len(g.canon(hallados+[item]).decode('utf8'))<=max_caracteres:
                hallados.append(item);return True
            return False
        for i in semillas:agregar(i,None)
        g.exigir(hallados,'El presupuesto no admite ni una ficha')
        elegidos={v['id']for v in hallados};rel={}
        for i in semillas:
            if i in elegidos:
                for j in permitidos[i]['rel']:
                    if j in permitidos and j not in elegidos:rel.setdefault(j,i)
        for i in sorted(rel,key=lambda i:(-scores[i],i)):
            if vecinos==0:break
            if agregar(i,rel[i]):vecinos-=1
        return hallados

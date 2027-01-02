"""Prueba de procedencia visual con un testigo y un control negativo.

Usa OpenCV con SIFT y NumPy ya instalados. Solo lee. No genera máscaras, imágenes ni datos clínicos.
"""
from pathlib import Path
import argparse,sys,json
RAIZ=Path(__file__).resolve().parents[1]
def ejecutar(original,escena,rect,semilla=46):
    try:
        import numpy as np
        import cv2 as cv
    except ImportError:
        raise ValueError('Esta prueba opcional requiere NumPy y OpenCV con SIFT. La consulta de láminas usa solo Python estándar.')
    cv.setNumThreads(1)
    cv.setRNGSeed(semilla)
    def imagen(f):
        if not f.is_file()or f.stat().st_size>32000000:raise ValueError('Elegí una imagen local de hasta 32 MB.')
        p=cv.imdecode(np.frombuffer(f.read_bytes(),dtype=np.uint8),cv.IMREAD_GRAYSCALE)
        if p is None or p.size>24000000:raise ValueError('Imagen no legible o de más de 24 megapíxeles.')
        return p
    a=imagen(original);b=imagen(escena)
    x,y,x2,y2=rect or (0,0,b.shape[1],b.shape[0])
    if not(0<=x<x2<=b.shape[1]and 0<=y<y2<=b.shape[0]):raise ValueError('El recuadro está fuera de la captura.')
    b=b[y:y2,x:x2]
    if not hasattr(cv,'SIFT_create'):raise ValueError('Esta versión de OpenCV no incluye SIFT.')
    detector=cv.SIFT_create(nfeatures=1300)
    p,sp=detector.detectAndCompute(a,None)
    q,sq=detector.detectAndCompute(b,None)
    r=dict(original=original.name,captura=escena.name,recuadro_px=[x,y,x2,y2],version=cv.__version__,resultado='sin coincidencia de textura comprobable',pares=0)
    if sp is None or sq is None or min(len(sp),len(sq))<2:return r
    m=cv.BFMatcher(cv.NORM_L2)
    def candidatos(origen,destino):
        return {n.queryIdx:n.trainIdx for n,z in m.knnMatch(origen,destino,k=2)if n.distance<0.72*z.distance}
    pq,qp=candidatos(sp,sq),candidatos(sq,sp)
    pares=sorted((i,j)for i,j in pq.items()if qp.get(j)==i)
    # Elegir una orientación por zona para que una textura repetida no vote varias veces.
    zonas=set();seleccion=[]
    for i,j in pares:
        region=tuple(int(t//8)for t in p[i].pt)
        if region in zonas:continue
        zonas.add(region);seleccion.append((p[i].pt,q[j].pt))
    r['pares']=len(seleccion)
    if len(seleccion)<16:return r
    u,z=np.asarray(seleccion,dtype=np.float64).transpose(1,0,2)
    test=np.arange(len(u))%4==0
    M,inliers=cv.estimateAffinePartial2D(u[~test],z[~test],method=cv.RANSAC,ransacReprojThreshold=2.8,maxIters=2500,confidence=0.995,refineIters=10)
    if M is None or inliers is None:return r
    pred=u@M[:,:2].T+M[:,2]
    err=np.linalg.norm(pred[test]-z[test],axis=1)
    buenos=z[~test][inliers.ravel().astype(bool)]
    gb=buenos.astype('float32')
    zona=abs(cv.contourArea(cv.convexHull(gb))) / b.size if len(gb)>2 else 0.
    r.update(ajuste=len(buenos),reserva=len(err),mediana_px=round(float(np.median(err)),3),
        p90_px=round(float(np.percentile(err,90)),3),cobertura=round(float(zona),4))
    if len(buenos)>=10 and zona>.08 and np.median(err)<2.8 and (err<4).mean()>=.75:
        r['resultado']='patrón compatible con reutilización de la foto'
        M[:,2]+=np.array([x,y])
        r['mapa_original_a_captura_px']=M.round(5).tolist()
    return r
def prueba():
    p=RAIZ/'assets/disecciones/to01.png'
    q=RAIZ/'assets/vistas/02.jpg'
    foto=ejecutar(p,q,(730,89,1123,419))
    unreal=ejecutar(p,q,(1,51,684,593))
    return dict(foto_en_el_panel=foto,modelo_en_el_panel=unreal,
        control_superado='mapa_original_a_captura_px'in foto and 'mapa_original_a_captura_px'not in unreal,
        limite='Contrasta la reutilización de píxeles. No mide la exactitud del modelo 3D, la identidad de una persona ni la profundidad del vaso.')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original',type=Path)
    p.add_argument('--captura',type=Path)
    p.add_argument('--rect',type=int,nargs=4,metavar=('X','Y','X2','Y2'))
    a=p.parse_args()
    if not a.original and not a.captura and not a.rect:r=prueba()
    elif a.original and a.captura:r=ejecutar(a.original,a.captura,a.rect)
    else:p.error('Indicá la pareja de archivos o dejá los dos vacíos para probar el ejemplo.')
    print(json.dumps(r,ensure_ascii=False,indent=2))
    return 0 if r.get('control_superado',True)else 1
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError)as exc:sys.exit(str(exc))

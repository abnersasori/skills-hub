"""Visor autónomo del protocolo, el grafo y las comparaciones. No usa la red."""
import sys,json
from pathlib import Path
from html import escape as esc
import grafos as g

CSS="""
*{box-sizing:border-box}html{scroll-padding-top:35px}body{max-width:1050px;margin:0 auto;padding:4vw;background:#faf9f4;color:#172829;font:17px/1.52 system-ui,sans-serif}h1,h2{font-family:Georgia,serif;line-height:1.15;font-weight:500}h1{font-size:clamp(2.6em,6vw,4.35em);letter-spacing:-.04em;margin:.22em 0 .45em}h2{font-size:2em;margin:1.4em 0 .5em}h3{margin:1.7em 0 .45em}b,a,strong,summary{color:#006652}.ceja{font:600 .84em/1.4 monospace;color:#9b431a;text-transform:uppercase;letter-spacing:.08em}
p{max-width:77ch}a{word-break:break-word}summary{cursor:pointer;padding:.5em 0}details{border-top:1px solid #ccd4cf;padding:.25em 0}details[open]>summary{font-weight:650}pre,code{white-space:pre-wrap;overflow-wrap:anywhere;font: .88em/1.45 monospace}table{border-collapse:collapse;width:100%;white-space:nowrap;font-size:.89rem;font-variant-numeric:tabular-nums}td,th{padding:10px;text-align:right;border-bottom:1px solid #d4dcd9}th{background:#18312f;color:white}td:first-child,th:first-child{text-align:left}.pan{overflow:auto}.grafo{display:flex;gap:13px;align-items:center;overflow:auto;padding:16px 3px}.grupo{flex:1;min-width:138px}.nodo{border:1px solid #749b91;border-top:4px solid #007660;background:white;padding:9px;font-size:.93em;margin-bottom:9px;overflow-wrap:anywhere}.nodo>summary{padding:0}.nodo small{display:block}.fra{font-size:.85em;color:#4a6263;line-height:1.35}.actual{background:#d6f1e2}.marca{border-left:4px solid #05775c;padding-left:16px}footer{margin:40px 0;padding-top:13px;border-top:1px solid #9aa}
"""
def fmt(x,n=2):
    return 's/d' if x is None else f'{x:.{n}f}'.replace('.',',')
def cuadro(r,seleccion):
    body=''
    for k,v in r.items():
        s=v['resumen']
        vals=[esc(k),f'{s["aceptados"]} / {s["n"]}',fmt(s['media']),str(s['errores']),str(s['llamadas']),
              fmt(s['entrada'],0),fmt(s['salida'],0),fmt(s['mediana_s'],3),fmt(s['total_s'],3)]
        body+='<tr class="'+('actual'if k==seleccion else '')+'">'+''.join('<td>'+t+'</td>'for t in vals)+'</tr>'
    return '<div class="pan"><table><thead><tr>'+''.join('<th>'+s+'</th>'for s in ['Grafo','Completos','Nota / 100','Errores','Consultas','Entrada','Salida','Mediana s','Total s'])+'</tr></thead><tbody>'+body+'</tbody></table></div>'
def esquema(grafo):
    niveles={}
    for k in g.orden(grafo):
        n=grafo['nodos'][k]
        niveles[k]=1+max((niveles[t] for t in n['dep']),default=0)
    html='<div class="grafo">'
    for i in range(1,1+max(niveles.values())):
        if i>1:html+='<b>→</b>'
        html+='<div class="grupo">'
        for k,v in niveles.items():
            if v!=i:continue
            n=grafo['nodos'][k];deps=', '.join(n['dep'])or 'entrada'
            params=esc(json.dumps(n['p'],ensure_ascii=False,indent=2))
            html+=f'<details class="nodo"><summary>{esc(k)}</summary><small>Operación · {esc(n["op"])}<br>Recibe · {esc(deps)}</small><pre>{params}</pre></details>'
        html+='</div>'
    return html+'</div>'
def informe(ruta):
    f=g.revisar(ruta)
    z=lambda n:g.leer(ruta/(n+'.json'))
    plan=z('protocolo');a=z('original');sel=z('seleccion')
    dev=z('desarrollo');test=z('reserva')
    html=['<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Comparación de grafos</title><style>'+CSS+'</style><body><main>',
          '<div class="ceja">Agentes general &nbsp; / &nbsp; Informe del ensayo</div><h1>Cómo dividir el trabajo</h1><p>'+esc(plan['objetivo'])+'</p>',
          '<p class="fra">Prueba nueva con variantes elegidas en desarrollo. Las filas verdes señalan la selección previa de cada modelo. Otras variantes pueden haberse seleccionado para otro modelo. Un guion de prueba con un solo ejecutor no establece transferencia.</p>']
    for m in plan['modelos']:
        d=f['resultado'][m]
        html+=['<h2>'+esc(m)+'</h2><p class="marca"><b>'+esc(d['estado'].capitalize())+'</b> · '+fmt(d['ganancia'])+' puntos. El procedimiento recomendado es <b>'+esc(d['recomendado'])+'</b>.</p>',
               '<h3>Casos de reserva</h3>',cuadro(test[m],sel['modelos'][m]),
               '<details><summary>Casos de desarrollo y selección previa</summary>',cuadro(dev[m],sel['modelos'][m]),'</details>',
               '<details><summary>Notas de reserva por caso</summary>']
        item=test[m];hs=list(item)
        html+=['<div class="pan"><table><tr><th>Caso</th>'+''.join('<th>'+esc(k)+'</th>'for k in hs)+'</tr>']
        for i,r in enumerate(item[a['id']]['filas']):
            html.append('<tr><td>'+esc(r['caso'])+'</td>'+''.join('<td>'+fmt(item[k]['filas'][i]['puntos'])+'</td>'for k in hs)+'</tr>')
        html+=['</table></div></details>']
    html+=['<p class="fra">Entrada y salida son tokens totales si el adaptador los informa. La duración excluye la preparación del servicio, la búsqueda y la carga de modelos. Un fallo recibe cero. Son observaciones de esta muestra.</p><h2>Grafos y parámetros</h2><p>Desplegá un nodo para ver sus dependencias y parámetros. Los niveles muestran el orden lógico. El ejecutor procesa las operaciones en serie.</p>',
           '<h3>Original · '+esc(a['id'])+'</h3>',esquema(a)]
    for p in sorted(ruta.glob('candidato-*.json')):
        u=g.leer(p);html+=['<h3>Variante · '+esc(u['grafo']['id'])+'</h3><p>'+esc(u['motivo'])+'</p>',esquema(u['grafo'])]
    html+=['<h2>Regla de decisión</h2><p>'+esc(plan['criterio'])+'</p><p>'+esc(plan['regla'])+' Umbral de '+fmt(plan['umbral'])+' puntos.</p>',
           '<footer>Archivos de verificación · '+ ' · '.join('<a href="'+p+'.json">'+p+'</a>'for p in ['protocolo','original','desarrollo','seleccion','reserva','decision'])+
           '<br><code>Protocolo '+f['protocolo']+'</code></footer></main></body></html>']
    (ruta/'informe.html').write_text(''.join(html),encoding='utf8')
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('Uso: python -B informe.py directorio-de-resultados')
    informe(Path(sys.argv[1]))

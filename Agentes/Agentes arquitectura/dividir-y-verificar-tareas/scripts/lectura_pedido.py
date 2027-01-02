"""Traduce instrucciones generales inequívocas al contrato público de parámetros.
Entrada: texto del usuario. No conoce plano, dimensiones, muebles ni resultados.
Los campos ausentes se dejan abiertos a Qwen. El motor normal resuelve la casa.
"""
import re,unicodedata

def normal(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c)).split())

VALORES={
 'prioridad':{'equilibrio':'equilibrio','circulacion':'circulación','paso':'circulación','privacidad':'privacidad','luz natural':'luz natural','alineacion':'alineación'},
 'paleta':{'libre':'libre','madera calida':'madera cálida','maderas calidas':'madera cálida','clara':'clara','contraste':'contraste','alto contraste':'contraste'},
 'luz':{'dia':'día','tarde':'tarde','noche':'noche','diurna':'día','nocturna':'noche','vespertina':'tarde'},
 'foco':{'principal':'principal','dormitorio principal':'principal','dormitorio 2':'secundario','segundo dormitorio':'secundario','dormitorio secundario':'secundario','secundario':'secundario','bano':'bano','sala':'sala','estar':'sala','sala de estar':'sala','comedor':'comedor','cocina':'cocina'},
 'reserva':{str(v):str(v)for v in (60,90,120)}
}
PREFIJOS={
 'prioridad':r'(?:prioriza(?:r)? +|priorice +|prioridad(?: espacial)?(?: *[:=] *| (?:para |a )?)|da(?:le)? prioridad (?:a|al) +|favorece +)(?:(?:el|la|al|un|una) )?',
 'paleta':r'(?:paleta(?: de (?:colores|materiales))?|familia de materiales)(?: *[:=] *| (?:de |en |con )?)',
 'luz':r'(?:luz|iluminacion|ambiente luminoso)(?: *[:=] *| (?:de |por la )?)',
 'foco':r'(?:(?:(?:dedica(?:r)?|asigna(?:r)?|reserva(?:r)?|destina(?:r)?) )?mas tiempo (?:al|a|para|en) +|(?:enfocate|concentrate) en +|foco(?: de trabajo)?(?: *[:=] *| (?:en )?))(?:(?:el|la) )?',
 'reserva':r'(?:reserva(?:r)?(?: de tiempo)?|guarda|deja)(?: *[:=] *| )'
}
# Si el texto niega, condiciona o compara una preferencia no se fija por la fuerza.
DUDA=r'\b(?:no|ni|sin|nunca|evita|evitar|menos|salvo|excepto|descarta|omiti|quiza|quizas|podria|tal vez|si|opcional|en vez de|o|u)\b'
def extraer(texto):
    votos={k:[]for k in VALORES}
    inciertas=set()
    for frag in re.split(r'[.;!\n]+|(?<=\?)',texto):
        if not frag.strip():continue
        s=normal(frag)
        for k,v in VALORES.items():
            opciones='|'.join(map(re.escape,sorted(v,key=len,reverse=True)))
            fin=r'\b'+(r' *(?:s|seg|segundos?)\b' if k=='reserva' else '')
            patron=r'\b'+PREFIJOS[k]+'('+opciones+')'+fin
            for m in re.finditer(patron,s):
                if re.search(DUDA,s)or '?' in frag or '¿' in frag:
                    inciertas.add(k);continue
                cola=s[m.end():]
                # Dos alternativas en una frase no son un mandato singular.
                if re.match(r'(?:\s*(?:,|/|y|e)\s*)(?:la |el |de )?(?:'+opciones+r')\b',cola):
                    inciertas.add(k);continue
                votos[k].append((v[m[1]],m[0]))
    fijos={};origen={};advertencias=[]
    for campo,datos in votos.items():
        op={a for a,z in datos}
        if len(op)>1 or campo in inciertas:
            advertencias.append(campo)
        elif len(op)==1:
            fijos[campo]=datos[0][0];origen[campo]=datos[0][1]
    return dict(parametros=fijos,coincidencias=origen,ambiguos=advertencias)

"""Casos ficticios en memoria. No camina el disco ni ejecuta tareas de limpieza."""
import os, json
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock
def ensayo(g):
    g=g["_dedup_domain"].__globals__
    if os.name!="nt":raise RuntimeError("El módulo bajo prueba usa las rutas de Windows.")
    base=r'C:\prueba-virtual-del-lector'
    app=base+r'\en uso\Mi visor.pyw'
    exe=r'C:\Python313\pythonw.exe'
    shell=[dict(name='Visor.lnk',target=exe,working_dir=base+r'\en uso',arguments='-X utf8 "Mi visor.pyw" --privado valor-omitido',icon_raw=base+r'\logo.ico,0')]
    scripts=g['_direct_python_script']
    assert scripts(exe,'-c "funcion()" datos.py',base)==''
    assert scripts(exe,'-m reto datos.py',base)==''
    assert scripts(exe,'-B -X utf8 "'+app+'"',base)==app
    with patch.dict(g,_run_ps_json=lambda ps:shell),patch('os.path.exists',return_value=True),patch('os.path.isfile',return_value=False):
        mal=g['get_desktop_shortcuts']()[0]
        assert not mal['target_exists'] and mal['python_script']==app and mal['icon_exists']
        assert 'valor-omitido' not in json.dumps(mal)
    with patch.dict(g,_run_ps_json=lambda ps:shell),patch('os.path.exists',return_value=True),patch('os.path.isfile',return_value=True):
        bien=g['get_desktop_shortcuts']()[0]
        assert bien['target_exists'] and app in g['get_shortcut_protected_paths']([bien])
    # Los dos protegidos aparecen primero para atacar la elección del maestro.
    fuente=base+r'\trabajo'
    candado=base+r'\vinculado'
    otra=base+r'\test'
    original=base+r'\outputs'
    def rutas(segunda):
        yield base, ['outputs','vinculado','en uso','trabajo','test'],[]
        for d in ['outputs','vinculado','en uso','trabajo']+(['test']if segunda else []):
            f=['igual.mp4']+(['.NO_BORRAR']if d=='vinculado'else[])
            yield base+'\\'+d,[],f
        yield base+r'\vinculado\otro',[],['igual.mp4']
    def marcas(p):
        return ['.NO_BORRAR']if g['norm_win'](p)==g['norm_win'](candado)else[]
    esperables=[fuente+r'\igual.mp4',otra+r'\igual.mp4']
    def meta(p):
        p=g['strip_lp'](p)
        return SimpleNamespace(st_file_attributes=0,st_nlink=1,st_dev=1,st_ino=esperables.index(p)+1 if p in esperables else 99,st_size=8,st_mtime_ns=1)
    def parcial(p,*a):
        assert p in esperables,p
        return b'contenido-virtual'
    def activo(p):return meta(p).st_ino,1
    ctx=ExitStack()
    with ctx:
        for w,fn in [('os.path.isdir',lambda p:True),('os.listdir',marcas),('os.path.islink',lambda p:False),('os.lstat',meta)]:
            ctx.enter_context(patch(w,fn))
        for w in ['os.rename','os.unlink','os.chmod','os.replace','os.link','os.remove']:
            ctx.enter_context(patch(w,side_effect=AssertionError('Se intentó escribir en un ensayo en memoria')))
        ctx.enter_context(patch.dict(g,get_desktop_shortcuts=lambda:[bien],is_dir_reparse=lambda p:False,is_cloud_only=lambda st:False,file_index=activo,partial_md5=parcial,sha256_full=parcial,phys_size=lambda p:8,_CreateHardLinkW=Mock(side_effect=AssertionError('No crear enlaces'))))
        assert g['is_protected_path'](original+r'\igual.mp4')[0]
        assert g['is_protected_path'](candado+r'\otro\igual.mp4')[0]
        resultados=[]
        for segunda in [False,True]:
            with patch('os.walk',side_effect=lambda p:rutas(segunda)):
                z=g['_dedup_domain']([base],"VIRTUAL",1,False)
                assert z['linked_or_eligible_files']==int(segunda),z
                assert z['candidate_pairs']==([dict(master=esperables[0],duplicate=esperables[1],bytes=8)]if segunda else [])
                resultados.append(z['candidate_pairs'])
        # Un candado entre la comparación de contenido y el último control invalida la pareja.
        def bloqueado(p):
            if g['norm_win'](p)==g['norm_win'](fuente):return ['NO_BORRAR.txt']
            return marcas(p)
        def tardio(p):
            if p==esperables[1]:ctx.enter_context(patch('os.listdir',side_effect=bloqueado))
            return parcial(p)
        with patch.dict(g,sha256_full=tardio),patch('os.walk',side_effect=lambda p:rutas(True)):
            assert g['_dedup_domain']([base],"VIRTUAL",1,False)['candidate_pairs']==[]
    return dict(ensayo='simulado, sin mutaciones',falta_pyw_detectada=True,argumentos_omitidos=True,con_una_libre=resultados[0],con_dos_libres=resultados[1],bloqueo_tardio_detectado=True)
if __name__=='__main__':
    import runpy
    print(json.dumps(ensayo(runpy.run_path(str(Path(__file__).with_name('limpieza_memoria.py')))),ensure_ascii=False,indent=2))

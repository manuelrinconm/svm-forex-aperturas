"""Pruebas de semántica sobre fuentes originales archivadas.
Uso: python verificar_adversidad.py DIRECTORIO_INSUMOS AUDITAR_PY
Solo datos sintéticos; no ejecuta las rutinas de carga o entrenamiento.
"""
import ast
import hashlib
from pathlib import Path
import sys
import zipfile

import numpy as np


def functions(source, names, **variables):
    tree = ast.parse(source)
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in selected} == set(names)
    env = dict(np=np, **variables)
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<funciones auditadas>', 'exec'), env)
    return env


def original(root, archive, member, names, **variables):
    paths = list(root.rglob(archive))
    assert len(paths) == 1, archive
    with zipfile.ZipFile(paths[0]) as z:
        members = [n for n in z.namelist() if Path(n).name == member]
        assert len(members) == 1, (archive, member)
        source = z.read(members[0])
    print(member, hashlib.sha256(source).hexdigest())
    return functions(source, names, **variables)


def path(values):
    # Cada punto se convierte en precio entero de décimas de pip.
    v = 110000 + np.asarray(values, dtype=np.int64)*10
    return np.column_stack([v[:-1], np.maximum(v[:-1], v[1:]), np.minimum(v[:-1], v[1:]), v[1:]])


def sides(a):
    yield a, 1
    yield 220000-a[:, [0, 2, 1, 3]], -1


def main():
    root = Path(sys.argv[1])
    code = Path(sys.argv[2]).read_bytes()
    print('auditar.py', hashlib.sha256(code).hexdigest())
    cur = functions(code, ['first_hit', 'test_hit'])
    pre = original(root, 'V31_fases_completas_2016_2024.zip', 'recalcular_fases.py', ['bounds','test'])
    post = original(root, 'V31_penalizacion_adversa_posterior.zip','validar_adverso_posterior.py',['posterior','test'])
    v4 = original(root,'V4_exploracion_2016_2024.zip','explorar_v4.py',['metrics','tests'])
    pilot = original(root,'V4_piloto_enero_2016.zip','piloto_v4.py',['candidates','synthetic_checks'])
    first = original(root,'V31_movimiento_tipico_objetivo_primero.zip','objetivo_primero.py',['evaluate','test_cases'])
    r1 = original(root,'R01_comparacion_sesiones_maestras_rangos_2016_2024.zip','comparar.py',['geometry'],TARGETS=(10,20,30,40,50),TOL=(0,10,20))
    r4 = original(root,'R04_XGBoost_volatilidad_recorrido_adversidad_2016_2024.zip','pruebas_orden.py',['bounds'])
    for m, func in [(cur,'test_hit'),(pre,'test'),(post,'test'),(v4,'tests'),(pilot,'synthetic_checks'),(first,'test_cases')]:
        m[func]()
    print('PASS seis grupos originales de pruebas sintéticas')
    # F=40 pips, los retrocesos internos son grandes pero no cruzan entrada.
    cases = [
        ('retrocesos internos', [0,30,1,40,2], 0,0),
        ('tocar entrada', [0,30,0,40,0], 0,0),
        ('adverso previo', [0,-4,30,1,40,2], 4,0),
        ('adverso posterior', [0,30,1,40,-8,3], 0,8),
        ('ambos', [0,-4,30,1,40,-8,3], 4,8),
        ('igualdad 20%', [0,-8,30,1,40,2], 8,0),
        ('supera 20%', [0,-9,30,1,40,2], 9,0),
    ]
    for name, values, a_pre, a_post in cases:
        accepted = int(a_pre<=8)
        for a,s in sides(path(values)):
            t=400
            assert pre['bounds'](a,s,t)[1:3] == (10*a_pre,10*a_pre)
            assert post['posterior'](a,s)[2:4] == (10*a_post,10*a_post)
            _,f,lo,hi = pilot['candidates'](a,s)
            assert f[-1]==t and lo[-1]==hi[-1]==10*a_pre
            fav,_,_,_,low,high,record = v4['metrics'](a[None],s)
            i = np.flatnonzero(record[0])[-1]
            assert fav[0,i]==t and low[0,i]==high[0,i]==a_pre*10
            result,_,lo,hi=first['evaluate'](a[None],s,t,20)
            assert result[0]==(1 if accepted else 3) and lo[0]==hi[0]==a_pre*10
            r=r1['geometry'](a[None],s)
            assert r['hit40'][0] and r['lo40'][0]==r['hi40'][0]==a_pre
            assert r4['bounds'](a,a[0,0],s,t,20)==(accepted,accepted)
            assert cur['first_hit'](a,s,t)==(accepted,accepted)
        print('PASS', name, '- ambos sentidos; F=40, A_pre=', a_pre,'A_post=',a_post)
    # El máximo y la perforación de la entrada están en la misma M1.
    a=np.array([[110000,110400,109909,110200]])
    for bars,side in sides(a):
        assert pre['bounds'](bars,side,400)[1:3]==(0,91)
        assert post['posterior'](bars,side)[2:4]==(0,91)
        assert cur['first_hit'](bars,side,400)==(0,1)
        assert r4['bounds'](bars,bars[0,0],side,400,20)==(0,1)
    print('PASS orden intraminuto indeterminado, ambos sentidos')
    # Primer objetivo limpio y adverso antes del máximo final: eventos distintos.
    for a,s in sides(path([0,30,-9,40,5])):
        assert cur['first_hit'](a,s,300)==(1,1)
        assert pre['bounds'](a,s,400)[1:3]==(90,90)
        assert cur['first_hit'](a,s,400)==(0,0)
    print('PASS diferencia primer objetivo / extremo dominante, ambos sentidos')
    print('FIN: 7 escenarios compartidos, simetría alcista/bajista y 2 controles adicionales.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Ejecutar sin -O')
    main()

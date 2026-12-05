#!/usr/bin/env python3
"""V27: assets CC0 do Poly Haven para a estrada à noite (HDRI, céu, árvores, capim, moitas, texturas). Baixa para assets/polyhaven/<id>/
e copia para teste_xavier/public/gps/ph/<id>/ (servido pelo Remotion). Uso: python3 tools/fetch_polyhaven27.py"""
import json, os, shutil, urllib.request, concurrent.futures as cf
UA = {'User-Agent': 'video3d-pipeline/0.2'}
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.join(HERE, 'assets', 'polyhaven')
PUB = os.path.join(os.path.dirname(HERE), 'teste_xavier', 'public', 'gps', 'ph')
TEX = ['asphalt_02', 'forrest_ground_01', 'brown_mud_leaves_01', 'rocky_trail', 'aerial_grass_rock']
HDRI = ['narrow_moonlit_road', 'qwantani_night_puresky']
MODELS = ['fir_tree_01', 'island_tree_02', 'tree_small_02', 'shrub_01', 'shrub_03', 'grass_medium_01', 'grass_medium_02', 'fern_02', 'dead_tree_trunk', 'boulder_01']
def get(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0: return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r, open(dst + '.part', 'wb') as o: o.write(r.read())
    os.replace(dst + '.part', dst)
def files(a): return json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{a}', headers=UA), timeout=30))
jobs, ok = [], {'tex': [], 'hdri': [], 'models': []}
for t in TEX:
    try:
        f = files(t)
        for m in ['Diffuse', 'nor_gl', 'Rough']: u = f[m]['1k']['jpg']['url']; jobs.append((u, f'{ROOT}/{t}/{os.path.basename(u)}'))
        ok['tex'].append(t)
    except Exception as e: print('sem', t, e)
for h in HDRI:
    try: u = files(h)['hdri']['2k']['hdr']['url']; jobs.append((u, f'{ROOT}/{h}/{os.path.basename(u)}')); ok['hdri'].append(h)
    except Exception as e: print('sem', h, e)
for m in MODELS:
    try:
        g = files(m)['gltf']['1k']['gltf']; jobs.append((g['url'], f'{ROOT}/{m}/{os.path.basename(g["url"])}'))
        for rel, inc in g['include'].items(): jobs.append((inc['url'], f'{ROOT}/{m}/{rel}'))
        ok['models'].append(m)
    except Exception as e: print('sem', m, e)
with cf.ThreadPoolExecutor(8) as ex: list(ex.map(lambda j: get(*j), jobs))
for a in ok['tex'] + ok['hdri'] + ok['models']:
    if os.path.isdir(f'{ROOT}/{a}'): shutil.copytree(f'{ROOT}/{a}', f'{PUB}/{a}', dirs_exist_ok=True, copy_function=os.link)
lic = json.load(open(f'{ROOT}/LICENSE.json')) if os.path.exists(f'{ROOT}/LICENSE.json') else {}
lic.setdefault('v27', ok); json.dump(lic, open(f'{ROOT}/LICENSE.json', 'w'), indent=1)
print('ok', len(jobs), 'arquivos', ok)

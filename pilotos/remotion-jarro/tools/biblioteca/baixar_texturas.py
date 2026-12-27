"""Baixa as texturas PBR CC0 da biblioteca de cenário (Poly Haven e ambientCG, ambos CC0 1.0) em 1K e grava
public/biblioteca/tex/<nome>/{cor,normal,rug,metal,ao,alfa}.jpg + public/biblioteca/tex/FONTES.json (fonte, URL, licença).
Uso: python3 tools/biblioteca/baixar_texturas.py"""
import io, json, urllib.request, zipfile
from pathlib import Path
from PIL import Image
OUT = Path('public/biblioteca/tex')
PH = {  # nome na biblioteca: id Poly Haven
    'concreto_piso': 'concrete_floor',
    'madeira': 'fine_grained_wood', 'casca_arvore': 'bark_brown_02', 'brita': 'gravel', 'asfalto': 'asphalt_02',
    'ferro_enferrujado': 'rusty_metal_02', 'chapa_azul': 'blue_metal_plate'}
ACG = {  # nome na biblioteca: id ambientCG
    'aco_placas': 'MetalPlates001', 'concreto_pintado': 'Concrete034', 'faixa_alerta': 'PaintedMetal016',
    'grade_piso': 'MetalWalkway013', 'aco_escovado': 'Metal009', 'metal_pintado': 'PaintedMetal012',
    'chapa_xadrez': 'DiamondPlate008C', 'folhagem': 'ScatteredLeaves008'}
MAPS_PH = {'cor': 'Diffuse', 'normal': 'nor_gl', 'rug': 'Rough', 'metal': 'Metal', 'ao': 'AO'}
MAPS_ACG = {'cor': '_Color', 'normal': '_NormalGL', 'rug': '_Roughness', 'metal': '_Metalness', 'ao': '_AmbientOcclusion', 'alfa': '_Opacity'}
UA = {'User-Agent': 'biblioteca-cenario/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
def salva(img, f):
    img = img.convert('L' if f.stem != 'cor' and f.stem != 'normal' else 'RGB'); img.thumbnail((1024, 1024)); img.save(f, quality=86)
fontes = json.loads((OUT / 'FONTES.json').read_text()) if (OUT / 'FONTES.json').exists() else {}
for nome, ident in PH.items():
    d = OUT / nome; d.mkdir(parents=True, exist_ok=True)
    if (d / 'cor.jpg').exists(): continue
    files = json.loads(get(f'https://api.polyhaven.com/files/{ident}'))
    for k, key in MAPS_PH.items():
        if key in files and '1k' in files[key]:
            fmt = 'jpg' if 'jpg' in files[key]['1k'] else 'png'
            salva(Image.open(io.BytesIO(get(files[key]['1k'][fmt]['url']))), d / f'{k}.jpg')
    fontes[nome] = dict(fonte='Poly Haven', id=ident, url=f'https://polyhaven.com/a/{ident}', licenca='CC0 1.0')
    print('ok', nome)
for nome, ident in ACG.items():
    d = OUT / nome; d.mkdir(parents=True, exist_ok=True)
    if (d / 'cor.jpg').exists(): continue
    z = zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={ident}_1K-JPG.zip')))
    for k, suf in MAPS_ACG.items():
        cand = [n for n in z.namelist() if suf in n and n.lower().endswith(('.jpg', '.png'))]
        if cand: salva(Image.open(io.BytesIO(z.read(cand[0]))), d / f'{k}.jpg')
    fontes[nome] = dict(fonte='ambientCG', id=ident, url=f'https://ambientcg.com/view?id={ident}', licenca='CC0 1.0')
    print('ok', nome)
(OUT / 'FONTES.json').write_text(json.dumps(fontes, indent=1, ensure_ascii=False))

# lista de mapas presentes (o carregador só pede o que existe)
import os
json.dump({n: sorted(f[:-4] for f in os.listdir(OUT / n)) for n in os.listdir(OUT) if (OUT / n).is_dir()}, open(OUT / 'mapas.json', 'w'), indent=0)

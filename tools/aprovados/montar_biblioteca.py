#!/usr/bin/env python3
"""Monta assets/aprovados/ (traço simples aprovado: rosto branco, contorno preto grosso, tronco cápsula, membros palito).
Fontes: folhas dos pacotes v4, v5, v6 e câmara v2 (docs/pacote-*/imagens-aprovadas) e os recortes delas em
pilotos/remotion-jarro/public/{v4,v5,v6,v2camara}. Nunca sobrescreve: arquivo existente com conteúdo diferente = erro.
Pacote inicial (estilo 3D/esculpido) e cenários fotorrealistas ficam FORA."""
import hashlib, json, os, sys
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DST = os.path.join(R, 'assets', 'aprovados'); PUB = os.path.join(R, 'pilotos', 'remotion-jarro', 'public')
DOC = os.path.join(R, 'docs')
CAM1 = 'Câmara de ar v1'; CAM2 = 'Câmara de ar v2'; JAR = 'Piloto Jarro 15 s (v4–v7)'
itens = []  # (destino, origem, quem, pose, pacote, videos)

def webp_bytes(src):
    if src.endswith('+'):  # pose inteira: camada sem volante + volante no cubo (rig.json)
        import io; base = src[:-1]; k = os.path.basename(base)[:-4]
        v = json.load(open(os.path.join(os.path.dirname(base), 'rig.json')))['poses'][k]['volante']
        a = Image.open(base).convert('RGBA'); b = Image.open(base[:-4] + '_volante.png').convert('RGBA')
        a.alpha_composite(b, (round(v['cubo'][0] - v['c'][0]), round(v['cubo'][1] - v['c'][1])))
        o = io.BytesIO(); a.save(o, 'WEBP', lossless=True, method=4); return o.getvalue()
    if src.endswith('.webp'): return open(src, 'rb').read()
    import io; b = io.BytesIO(); Image.open(src).save(b, 'WEBP', lossless=True, method=4); return b.getvalue()

def add(dest, src, quem, pose, pacote, videos):
    itens.append((dest, src, quem, pose, pacote, videos))

# folhas originais (como recebidas)
F = [('rafael-folha-poses-simples.webp', 'pacote-aprovado-v4/imagens-aprovadas/poses-simples.webp', 'Rafael', '8 poses (folha)', 'v4'),
     ('rafael-folha-poses-extras.webp', 'pacote-aprovado-v5/imagens-aprovadas/rafael-poses-extras.webp', 'Rafael', '10 poses (folha)', 'v5'),
     ('rival-folha-poses.webp', 'pacote-aprovado-v5/imagens-aprovadas/rival-poses.webp', 'Rival', '6 poses (folha)', 'v5'),
     ('prefeito-folha-poses.webp', 'pacote-aprovado-v5/imagens-aprovadas/prefeito-poses.webp', 'Prefeito', '4 poses (folha)', 'v5'),
     ('rafael-folha-transicao-jarro.webp', 'pacote-aprovado-v6/imagens-aprovadas/rafael-transicao-jarro.webp', 'Rafael', '5 poses com jarro (folha)', 'v6'),
     ('prefeito-folha-extras.webp', 'pacote-aprovado-v6/imagens-aprovadas/prefeito-extras.webp', 'Prefeito', '4 poses (folha)', 'v6'),
     ('rafael-folha-sentado.webp', 'pacote-camara-v2/imagens-aprovadas/rafael-sentado.webp', 'Rafael', 'sentado olhando o manômetro (folha)', 'câmara v2'),
     ('rafael-folha-valvula.webp', 'pacote-camara-v2/imagens-aprovadas/rafael-valvula.webp', 'Rafael', '3 poses na válvula (folha)', 'câmara v2'),
     ('rival-folha-correndo.webp', 'pacote-camara-v2/imagens-aprovadas/rival-correndo.webp', 'Rival', 'ciclo de corrida, 4 quadros (folha)', 'câmara v2')]
VF = {'v4': f'{JAR}; {CAM1}; {CAM2}', 'v5': f'{JAR}; {CAM1}; {CAM2}', 'v6': JAR, 'câmara v2': CAM2}
for d, s, q, p, k in F: add('folhas/' + d, os.path.join(DOC, s), q, p, k, VF[k])

def slug(n): return n.replace('_', '-')
# usos medidos nos roteiros (câmara v1/v2 usam Rafael v4 1,3,6,7,8 + v5 4,5,7–10 e Rival v5 1–4)
USO = {('v4', 'rafael', '1'): [JAR, CAM1, CAM2], ('v4', 'rafael', '3'): [JAR, CAM1, CAM2], ('v4', 'rafael', '6'): [JAR, CAM1],
       ('v4', 'rafael', '7'): [JAR, CAM1, CAM2], ('v4', 'rafael', '8'): [JAR, CAM1, CAM2],
       ('v5', 'rafael', '4'): [JAR, CAM1], ('v5', 'rafael', '5'): [JAR, CAM1, CAM2],
       **{('v5', 'rafael', str(n)): [JAR, CAM1, CAM2] for n in (7, 8, 9, 10)},
       **{('v5', 'rival', str(n)): [JAR, CAM1, CAM2] for n in (1, 2, 3, 4)}}
vistos = {}
for pac in ('v4', 'v5', 'v6'):
    for quem in ('rafael', 'rival', 'prefeito'):
        rig = os.path.join(PUB, pac, quem, 'rig.json')
        if not os.path.exists(rig): continue
        poses = json.load(open(rig))['poses']
        for n, info in poses.items():
            nome = slug(info['nome']); uso = '; '.join(USO.get((pac, quem, n), [JAR]))
            base = f'{quem}-{nome}'
            if base in vistos and vistos[base] != pac: base += f'-{pac}'
            vistos[base] = pac
            Q = quem.capitalize()
            add(f'{quem}/{base}.webp', os.path.join(PUB, pac, quem, f'pose_{n}.png'), Q, info['nome'].replace('_', ' '), pac, uso)
            pis = os.path.join(PUB, pac, quem, f'pose_{n}_pisca.png')
            if os.path.exists(pis): add(f'{quem}/{base}-pisca.webp', pis, Q, info['nome'].replace('_', ' ') + ', olhos fechados (piscada)', pac, uso)
            corpo = os.path.join(PUB, pac, quem, f'corpo_{n}.png')
            if os.path.exists(corpo): add(f'{quem}/pecas/{base}-corpo.webp', corpo, Q, info['nome'].replace('_', ' ') + ', corpo sem cabeça (montagem 2.5D)', pac, uso)
            for suf, txt in (('', 'cabeça'), ('_pisca', 'cabeça piscando')):
                cab = os.path.join(PUB, pac, quem, f'cab_{n}{suf}.png')
                if os.path.exists(cab): add(f'{quem}/pecas/{base}-cabeca{suf.replace("_", "-")}.webp', cab, Q, f'{txt} da pose {info["nome"].replace("_", " ")}', pac, uso)
V2 = [('rafael/rafael-sentado-manometro.webp', 'rafael_sentado_1.png', 'Rafael', 'sentado na cadeira, mão no ouvido, olhando o manômetro'),
      ('rafael/rafael-sentado-manometro-pisca.webp', 'rafael_sentado_1_pisca.png', 'Rafael', 'sentado, olhos fechados (piscada)'),
      ('rafael/rafael-valvula-alcancando.webp', 'rafael_valv_1.png+', 'Rafael', 'alcançando a válvula'),
      ('rafael/rafael-valvula-segurando.webp', 'rafael_valv_2.png+', 'Rafael', 'as duas mãos no volante da válvula'),
      ('rafael/rafael-valvula-girando-esforco.webp', 'rafael_valv_3.png+', 'Rafael', 'girando a válvula com esforço'),
      ('rafael/pecas/rafael-valvula-alcancando-sem-volante.webp', 'rafael_valv_1.png', 'Rafael', 'pose alcançando sem o volante (camada de baixo)'),
      ('rafael/pecas/rafael-valvula-segurando-sem-volante.webp', 'rafael_valv_2.png', 'Rafael', 'pose segurando sem o volante (camada de baixo)'),
      ('rafael/pecas/rafael-valvula-girando-esforco-sem-volante.webp', 'rafael_valv_3.png', 'Rafael', 'pose girando sem o volante (camada de baixo)'),
      ('rafael/pecas/rafael-valvula-alcancando-volante.webp', 'rafael_valv_1_volante.png', 'Rafael', 'camada do volante da pose alcançando'),
      ('rafael/pecas/rafael-valvula-segurando-volante.webp', 'rafael_valv_2_volante.png', 'Rafael', 'camada do volante da pose segurando'),
      ('rafael/pecas/rafael-valvula-girando-esforco-volante.webp', 'rafael_valv_3_volante.png', 'Rafael', 'camada do volante da pose girando')]
for i in range(1, 5):
    V2 += [(f'rival/rival-correndo-{i}.webp', f'rival_corre_{i}.png', 'Rival', f'corrida, quadro {i} de 4'),
           (f'rival/rival-correndo-{i}-pisca.webp', f'rival_corre_{i}_pisca.png', 'Rival', f'corrida, quadro {i} de 4, piscada')]
for d, s, q, p in V2: add(d, os.path.join(PUB, 'v2camara', s), q, p, 'câmara v2', CAM2)

conflito = []
for d, s, *_ in itens:
    out = os.path.join(DST, d); os.makedirs(os.path.dirname(out), exist_ok=True); b = webp_bytes(s)
    if os.path.exists(out):
        if hashlib.md5(open(out, 'rb').read()).hexdigest() != hashlib.md5(b).hexdigest(): conflito.append(d)
        continue
    open(out, 'wb').write(b)
if conflito: sys.exit('NÃO sobrescrito (asset aprovado existente difere; pedir ok do Bruno): ' + ', '.join(conflito))
json.dump([dict(arquivo=d, origem=os.path.relpath(s.rstrip('+'), R) + (' + volante' if s.endswith('+') else ''), quem=q, pose=p, pacote=k, videos=v) for d, s, q, p, k, v in itens],
          open(os.path.join(DST, 'indice.json'), 'w'), ensure_ascii=False, indent=1)
print(len(itens), 'assets')

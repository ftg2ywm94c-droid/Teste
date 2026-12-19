# Ele pagou caro pra perder — rascunho 540x960 (NÃO POSTAR)

Arquivo: `out/rascunho.mp4` (vídeo da engine + `out/mix.wav` de `tools/sfx_mix_pagou.py`).

## ffprobe
- Vídeo: h264, 540x960, 30 fps, 1806 quadros
- Áudio: aac, 48 kHz, estéreo
- Duração: 60,2 s; tamanho 16,9 MB; 2,24 Mb/s

## Som
- Programa final: **−14,2 LUFS** integrado, LRA 2,1 LU, pico verdadeiro **−2,0 dBTP**
  (limitador na junção: sem ele o AAC passava de 0 dBFS, +0,4).
- Voz −14,0 LUFS. Música −39 LUFS (25 LU abaixo da voz), corta em 56,4 s antes da última frase. Efeitos −25,2 LUFS.
- Lista de efeitos com tempo: `out/efeitos.md` (24 efeitos).

## Checks da engine (`engine check --video`): PASS
- **Cabeça:** Rafael 1,042, Rival 1,042, atendente (owner) 1,041 (alvo 1,01–1,09).
- **Rim:** Rafael +430%, Rival +587%, atendente +493% (mínimo +20%).
  - guest e fur saíram da lista checada: ficam fora do quadro o filme todo, não há rosto para medir.
- **Câmera:** 19 tomadas PASS.
  - No 1º rascunho havia trancos isolados em rodovia, close, assina e nas três tomadas do posto.
  - Tomadas do posto: mesmo enquadramento, deriva com saída e chegada amaciadas.
  - rodovia, close e assina: mais suavização.
- **Pés:** 3001 amostras, deslize máximo 0,0002 px (alvo < 2).
  - No 1º rascunho havia 106 px no "ninguém aceitou": o Rafael e o atendente giravam com o pé colado no chão.
  - Agora o giro é em dois passos, e o pé plantado guarda posição e direção.

## Física de contato (`tools/check_contact.py`, filme inteiro, a cada 3 quadros): PASS
- 602 quadros testados, 0 falhas em todas as categorias:
  - corpo × objeto
  - corpo × corpo
  - pés enterrados ou flutuando
  - locomoção
  - câmera
- Pior folga corpo × objeto: 0,033 (tolerância 0,035), em 46,8 s, mão do atendente na parede do posto.
- Menor folga da câmera: 0,15 (obra, 29,0 s).
- Trechos corrigidos, todos refeitos e retestados quadro a quadro:
  - mão na mesa (20 s e 49–55 s)
  - soltura da caneta (20,5–21 s)
  - planta × corpo do rival (24,5 s)
  - contas × cabeça (53 s)
  - pé na laje de concreto (31 s)
  - cabeça × placa (35,7 s)
  - confete e chuva
- Relatório: `out/contato-final.json`. Zoom nos contatos: `out/contatos-zoom.jpg`.

## Câmera e personagem dentro de geometria (`tools/check_clipping.py`): PASS
- câmera 0, cabeças 0, pés 0 falhas.

## Legenda × corpo (`tools/check_captions_body.py`): PASS
- 602 quadros testados.

## Beats 5, 6 e 9: mesmo ângulo
- `out/beats-5-6-9.jpg`: obra/placas (30,15 s), inauguração (35,95 s), revelação com o posto apagado (56,55 s) e aceso (59,5 s).
- Mesmo enquadramento de partida nas três tomadas.

## Blender × engine
- **Blender 5.2.6 LTS** (`blender/models.py` → `assets/*.npz`), 27 modelos:
  - pista (módulo e ponte), placas (km, velocidade, pedágio à frente, posto à frente), praça de pedágio
  - posto com bombas, mesa, contrato, planta, envelope
  - escavadeira (base e braço), rolo (corpo e cilindro), corte de rocha, arco da inauguração
  - caminhão e rodas, carro e rodas, casinha, árvore, sofá, tigela, remédio
- **Engine** (`engine.characters.pose`, traço de tinta):
  - Rafael, Rival, atendente e o cachorro gigante (mesmo traço dos bonecos)
  - confete com rastro, chuva, rachaduras e contas (pintadas no `look.glsl`)
  - céu e terreno

# E se? · A vila do silêncio — relatório do rascunho 540x960 (NÃO POSTAR, calibração privada)

Data: 19/12/2026 · Voz: Luciano (não regenerada) · Arquivo: `out/draft.mp4` · Blender oficial: 5.2.6 LTS

## Arquivo
- 540x960, H.264 High yuv420p, 30 fps, 1758 quadros, 58,6 s; áudio AAC 48 kHz estéreo 192 kb/s (`ffprobe.txt`).
- Montagem: render completo da engine + planos do carro (quadros 994–1269, 33,1–42,3 s) renderizados de novo com os
  modelos do Blender 5.2.6 e emendados (PSNR 46 dB contra os renders novos; 44,7 dB contra o trecho antigo: diferença
  invisível, como previsto). Áudio: a mix nova (`tools/sfx_mix.py`), não a da engine.

## Checks da engine (`engine-check.txt`, `checks.json`) — PASS, 0 FAIL
- Cabeça (7 personagens): PASS, razão 1,041–1,042 (alvo 1,01–1,09).
- Rim light (7): PASS.
- Câmera (24 planos): PASS. Maiores trancos isolados: estrela 4,90 %, avalanche 4,22 %, carro 2,86 % (limite 5 %);
  rotação isolada máx. 0,050° (avalanche; limite 0,1°). Gancho: projetil 1,33 %, encosta 0,03 %.
- Pés: PASS, 2347 amostras, deslize máx. 0,0014 px.

## Testes EXTRA (do Claude)
| Teste | Resultado | Onde |
|---|---|---|
| Câmera/cabeça/pés dentro da geometria (`tools/check_clipping.py`) | PASS: 0 falhas de câmera, 0 de cabeça, 0 de pés; câmera mais perto de superfície em 52,2 s (avalanche), acima do limite | `clipping.json` |
| Legenda sobre corpo/rosto (`tools/check_anchors_captions.py`) | nenhuma | toda a duração |
| Âncoras | 12/12 OK: dispara 0,83 · desce 3,83 · ponte 9,28 · mala 9,73 · Bruno 12,13 · estrondo 14,50 · silêncio 20,00 · frear 28,76 · fracas 32,22 · freou 48,40 · avalanche 49,65 · pijama 57,27 | `ancoras.json` |
| Fechamento 54,9–58,6 s escuro/quebrado | 0 quadros escuros (luma mín. 131/255); único salto = corte planejado em 56,35 s | — |
| Carro: âncoras | carro 34,60 · punhado 36,76 · freada 39,74 · para-brisa 41,28 mantidas | — |

## Loudness (`loudness.json`, `loudness-draft.txt`)
- Programa final medido no mp4: **-14,0 LUFS integrado**, LRA 3,5 LU, pico -1,4 dBFS (true peak da mix: -1,5 dBTP).
- Voz -14,2 LUFS · música -39,2 LUFS no trecho com música = **25,0 LU abaixo da voz** · efeitos -20,5 LUFS.
- Música corta em 49,3 s (antes da avalanche); depois só silêncio total (54,05–54,9 s), vento leve e sino abafado no "pijama".
- Efeitos e ambiência levam ducking de até 4 dB sob a fala.

## Efeitos com timestamp
39 entradas em `efeitos.md` (cada ocorrência sintetizada com semente própria: nenhuma repetição idêntica). Destaques:
estrondo com eco 0,83 · assobio 0,90–3,70 · impacto abafado 3,70 · rumble 3,83 · passos 6,55–11,9 · mala 9,73 ·
sino distante 12,13 · janela 12,75 · cama 13,35 · estrondo distante 14,50 · marteladas 16,20/16,42/16,66 ·
canhão desligando 16,61 · sino de lã 20,99 · porta acolchoada 22,62 · esqui 27,2 · estalo da camada 32,25 ·
motor 33,15 · porta 37,45 · partida 37,85 · freada 39,74 · placa escorregando 40,54 · placa no para-brisa 41,28 ·
limpador 41,73/42,01 · vento crescendo 46,0 · freada do esqui 48,35 · rachadura 48,6 · avalanche 49,4–54,05 ·
silêncio 54,05 · sino abafado 57,27.

## O que veio do Blender e o que veio da engine
- **Blender 5.2.6 LTS** (`blender/models.py` → `assets/*.npz`): carroceria do carro (21.396 tri), placa de neve única
  (27.648 tri), carreta do canhão (5.400 tri).
- **Engine**: cano do canhão (torno), projétil esférico, cabine do carro (colunas, teto, limpadores, para-brisa e
  vidro traseiro abertos), motorista, camadas da montanha, personagens, cenário, neve/pó/partículas, legendas.
- Troca 4.2 → 5.2.6: uma correção de 3 linhas em `mat_slot` (espaço de material vazio do booleano). Superfície idêntica;
  6 + 80 triângulos com outra diagonal em áreas invisíveis (`blender-4.2-vs-5.2.jpg`), aceito pelo Bruno.

## Mudanças desta rodada (no vídeo)
- Gancho: câmera atrás da bola, freia ~23 m antes do impacto; impacto 16 m mais acima na encosta; novo plano
  `encosta` (4,85–6,38 s) mostra a neve parando longe do hotel e das casas.
- Carro: motorista visível pelo vidro (traseiro aberto, câmera mais baixa); barrancos da estrada lisos (sem blocos);
  pó do impacto sem "bolinhas"; enquadramento do para-brisa mostra a placa inteira.

## Pontos para o pente fino
- 40 s (freada): plano fechado do pé no pedal, escuro por natureza (como na referência).
- 54 s: quadro quase todo branco (hotel engolido pela avalanche, só a chaminé) — intencional, antes do silêncio.
- 58 s (ajustado a pedido do Bruno): câmera final reposicionada. O prefeito aparece inteiro, olhando para a câmera, com cerca de 20 % da altura
  do quadro (antes ~12–15 %), a vila da maquete à esquerda e os pés acima da faixa da legenda. Escolhida por busca numérica com
  teste de oclusão contra o cenário: as opções mais próximas batiam em casas ou mostravam a copa de um pinheiro no rodapé.
  Plano final renderizado de novo e emendado (quadros 1690–1757). Check da engine PASS (maquete: tranco isolado 1,40 %),
  nenhuma legenda sobre corpo e nenhuma falha de clipping.

## Entregáveis
`draft.mp4`, `ffprobe.txt`, `sheet.jpg` (segundo a segundo), `comparacao.jpg` (0, 1, 2, 4, 10, 20, 35, 45, 58 s),
`teste-canhao.jpg`, `teste-carro-1.jpg`, `teste-carro-2.jpg`, `engine-check.txt`, `checks.json`, `clipping.json`,
`loudness.json`, `loudness-draft.txt`, `efeitos.md`, `blender-4.2-vs-5.2.jpg`.
Prévia 1080x1920 só com o ok do Bruno.

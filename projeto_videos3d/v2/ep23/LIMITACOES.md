# V23 "Os bastões de contagem" (história de ficção baseada em fatos reais): registro e limitações

## Entrega (2026-11-29)
- `v2/ep23/out/23_bastoes_1080x1920.mp4` (não vai para o git): 68,2 s, 2046 quadros, **render nativo 1080x1920** (Remotion + three.js, composição `BastoesShort`), 30 fps, H.264 + AAC.
- QC: ver `qc_report_23.json` (números da montagem final abaixo).
- Capa: `thumbnails/23_bastoes_capa.jpg`, quadro 1785 (59,5 s, o painel da Câmara dos Lordes pegando fogo) do próprio vídeo + Poppins (`v2/ep23/capa.py`).
- Narração: `narracao/23_vozes/N3.mp3` = `narracao/23_narracao.mp3` (ElevenLabs eleven_v3, pt, voz Luciano, sem mudar a velocidade). N1 e N2 guardados.
- Fatos e fontes: `roteiros/23_bastoes.md` (Wikipedia "Tally stick" e "Burning of Parliament", Science Museum Group, UK Parliament). Ficção: a moleira, o cobrador, o ano 1290 e as 10/13 moedas.

## Correções feitas depois do 1º render
- Cenário HD (pedido do usuário): `decor.ts` com pedra, tijolo, lajes, tecido, veludo, dourado, tapeçarias, tábuas e folhas em textura + relevo; moinho em enxaimel; sombra quente nos interiores.
- 57,8–59,7 s, Câmara dos Lordes: a câmera entrava num banco vermelho (tela toda vermelha). Causas: a grade do piso ficava embaixo da 1ª fileira de bancos, o piso (plano de um lado só) era vazado visto de dentro do duto, a grade era uma tira fina. Feito: corredor nos bancos do lado sul (x 24,7–26,5), face de baixo do piso sobre o duto com abertura só na grade, grade com moldura e 5 barras, câmera sobe pela grade (nova chave em 58,85 s), fogo do painel começa 0,6 s antes ("naquela noite"). Lote antigo: `frames/_antigos/B6_incendio_v1`.
- Placa "INSCREVA-SE" na parede do moinho (sugestão do usuário, ESTILO §12). Lotes antigos sem a placa: `frames/_antigos/B1_moinho_v1`, `B2_volta_v1`.

## Limitações conhecidas
- 0–2 s: abre num close da mão vazia do cobrador contra a parede; o bastão só entra no quadro depois das moedas.
- 24,9–25,3 s: na passagem de bastão da moleira para o cobrador, a câmera passa colada na cabeça dele (~8 quadros com o rosto enchendo a tela). É movimento contínuo, não corte.
- 58,5–58,9 s: o fogo da grade quase não aparece quando a câmera passa por ele (efeito encolhe perto da lente); 59,9–60,3 s a câmera olha o teto antes do fogo do telhado.
- Placa "INSCREVA-SE": o sino quase some no desfoque; a placa pega o tom frio da manhã (lê como madeira acinzentada).
- Reboco do moinho ainda acinzentado.
- Loop: o último quadro (bastão queimado boiando no rio) é diferente do quadro 0 (mão recebendo moedas); há corte visível na volta do loop (permitido pelo ESTILO §10: corte só no loop).

## Física e câmera conferidas nos quadros (ESTILO §11)
Conferido 1 quadro a cada 2 s + recortes nos trechos de passagem:
- Mãos: moedas caem na mão e empilham na palma; o bastão fica preso entre as mãos da moleira e do cobrador (pontos de mão projetados no objeto 3D); na mesa do Tesouro as metades passam das mãos para a mesa (28,35–28,9 s) sem saltar.
- Andar: cobrador na estrada e funcionários no porão com pés no chão e sombra de contato; corpo virado para a direção do andar.
- Carroça na rampa com rodas no chão; bastões dentro da caçamba.
- Luz: interiores iluminados por tochas, velas e fornalha (sombra quente); exteriores com sol da manhã/outono; incêndio ilumina o painel e o telhado.
- Câmera com assunto: segue moedas → bastão → cobrador → bastão na mesa → carroça → pá → fogo no duto → grade → painel → telhado → bastão no rio. Sem câmera em cenário vazio, salvo os ~0,4 s do teto (60 s).
- Colisão: depois da correção, a câmera não atravessa paredes, bancos nem personagens (conferido 57–61 s quadro a quadro em teste).

## Montagem final (v0.30, 2026-11-29)
- QC 15/15 aprovado: 2046 quadros, 68,2 s, 30 fps, h264 yuv420p + aac 48 kHz, 1080x1920 nativo (sem ampliação).
- Áudio: −14,3 LUFS, pico −1,8 dBTP; narração alinhada (atraso 0 ms, correlação 0,969).
- 0 trechos pretos, 0 congelados, 0 cortes de cena detectados (limiar 0,4). A emenda do loop segue com diferença (início ≠ fim), permitido pela §10.
- Varredura de quadros: nenhum quadro vazio. Maiores saltos: passagem da cabeça (quadros 748–757) e o bastão sendo partido (865), ambos intencionais.
- Placa "INSCREVA-SE" visível e discreta na parede do moinho (conferida nos quadros 150, 250, 400).

## v23b — câmera mais aberta (2026-11-30)
- Pedido do usuário: "tire um pouco do zoom". Campo de visão × 1,22 (tan) em todo o vídeo; os 6 lotes renderizados de novo.
- QC 15/15: 2046 quadros, 68,2 s, 1080x1920 nativo, −14,3 LUFS, pico −1,8 dBTP, 0 cortes de cena, nenhum quadro vazio.
- Capa refeita do quadro 1785 da versão nova. Versão anterior: `out/23_bastoes_1080x1920_v1_zoom_fechado.mp4` e `frames/_antigos/*_zoom1`.

## v23c e v23d — pente fino §13 (2026-11-30 / 12-01)
- v23c: telhado com as duas faces (`side: DoubleSide`); câmera afastada nos closes (19–22 s, 29–39 s, 47 s, 51 s, 58 s); 61 s olha o telhado em chamas.
- Pente fino dos quadros finais da v23c (1 a cada 10) achou: bastão na frente do rosto do escrivão (29–41 s), tela cheia de tijolo na fornalha/chaminé (55–57 s), banco colado na lente na saída da grade (58–59 s).
- v23d: bastão na mesa deslocado 0,27 m para o lado do rosto (`cast23.ts` ON_TABLE) e câmera centrada entre os dois; teto da fornalha com a boca da chaminé, chaminé aberta a oeste (duas barras de ferro) com chamas subindo; câmera passa por fora e entra pelo lado aberto; saída reta pela grade a 1,9 m.
- Refeito: lotes B3–B6. B1 e B2 sem mudança. Um reinício do contêiner interrompeu o B6 uma vez (refeito inteiro).
- Pente fino final nos quadros renderizados: sem superfície transparente, sem câmera dentro de personagem, sem céu vazio.
- O que ainda fica (curto, aceito): ~0,3 s de transição dentro do duto (quadros 1690–1710, tijolo e tábua), 1 quadro de travessia da borda da grade (1750) e ~0,3 s olhando o buraco do telhado por dentro (1800). O close do escrivão (29–41 s) é longo, mas tem órbita lenta e mudança de expressão.
- QC 15/15: 2046 quadros, 68,2 s, 1080x1920 nativo, −14,3 LUFS, −1,8 dBTP, 0 cortes de cena. Capa: quadro 1785.

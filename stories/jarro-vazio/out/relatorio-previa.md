# O jarro vazio derrubou o rival: correção de câmera alta + thumbnails (NÃO POSTAR)

HISTÓRIA DE FICÇÃO (só no selo, fora do frame). Prévia 1080x1920 aprovada pelo Bruno; render final só com novo ok.

## (a) Câmera alta aplicada nos 13 beats
Olho entre 2,2 e 3,5 m na escala do boneco (~3,3 m), sempre mirando para baixo (inclinação negativa em todos os
quadros do filme: de −7° a −25°). Nenhum quadro olha para cima. Overlap entre movimentos: 0,5 s.

Altura e inclinação na chegada de cada movimento (no túnel, a altura é medida do chão do túnel):

| beat | movimento | chegada (s) | palavra | escala | curva | olho na chegada: altura | inclinação |
|---|---|---|---|---|---|---|---|
| gancho | b1_desliza_dir | 2.54 | vazio | 1.15 | pico_suave | 3.06 m | -13° |
| doze | b2_janela | 3.71 | 12 | 1.15 | pico_suave | 3.52 m | -8° |
| riso | b3_close_rival | 8.22 | ordens | 1.49 | pico_suave | 2.91 m | -12° |
| escuta | b4_escuta | 11.20 | jarro | 1.32 | freio_longo | 3.10 m | -18° |
| poeira | b5_poeira | 13.08 | pulou | 1.21 | pico_suave | 3.19 m | -19° |
| poeira | b5b_rival_ri | 15.05 | Depois | 1.22 | pico | 2.99 m | -15° |
| agua | b6_agua | 16.77 | tremeu | 1.17 | pico | 3.03 m | -18° |
| brinde | b7_brinde | 19.17 | brindou | 1.10 | pico_suave | 3.12 m | -16° |
| copo | b8a_levanta | 21.90 | ouvir | 1.03 | pico_suave | 3.39 m | -25° |
| copo | b8_copo | 23.35 | copo | 1.19 | pico | 3.21 m | -22° |
| escavacao | b9_tremor | 26.50 | tremor | 1.14 | pico_suave | 3.02 m | -14° |
| escavacao | b9_desce_tunel | 28.39 | cavava | 1.30 | pico_suave | 3.54 m (túnel) | -7° |
| escavacao | b9c_sobe | 29.47 | muralha | 1.17 | pico_suave | 2.34 m | -9° |
| pedra | b10_laje | 31.45 | pedra | 1.05 | pico | 2.58 m | -13° |
| queda | b11_corte | 34.71 | rival | 1.18 | pico_suave | 3.42 m (túnel) | -8° |
| queda | b11_impacto | 35.92 | caiu | 1.51 | pico | 3.08 m (túnel) | -14° |
| queda | b11b_escavadores | 38.01 | escavadores | 1.56 | pico_suave | 2.84 m (túnel) | -12° |
| sino | b12_grade | 40.24 | fechou | 1.46 | pico_suave | 2.67 m (túnel) | -11° |
| adega | b13_adega | 43.57 | adega | 1.03 | pico | 3.21 m (túnel) | -11° |

Faixa medida quadro a quadro em cada beat (`out/altura-camera.txt`):

| beat | altura | inclinação |
|---|---|---|
| 1 gancho | 3,00–3,48 m | −9° a −13° |
| 2 doze guardas | 3,31–3,53 m | −8° a −11° |
| 3 riso (close do zombador) | 2,90–3,30 m | −11° a −17° |
| 4 escuta | 2,97–3,16 m | −17° a −19° |
| 5 poeira | 2,99–3,20 m | −15° a −20° |
| 6 água | 2,99–3,06 m | −15° a −18° |
| 7 brinde | 3,06–3,26 m | −15° a −20° |
| 8 copo | 3,21–3,40 m | −20° a −25° |
| 9 escavação | 3,0 m no salão, 3,0–3,5 m no túnel | −7° a −19° |
| 10 pedra | 2,6 m no salão | −9° a −16° |
| 11 queda (virada) | 2,4–3,4 m no túnel | −7° a −16° |
| 12 grade/sino | 2,58–3,10 m no túnel | −10° a −13° |
| 13 adega | 3,11–3,40 m no túnel | −11° a −12° |

Beats 9, 10 e 11: a câmera desce e sobe pelo lado aberto do corte da terra, sempre olhando para baixo e a 6 m ou
mais da borda do piso (z ≥ 9,6; a borda fica em z 4). Nesse trecho o olho cruza o nível do piso do salão por fora do
prédio, por isso a medição quadro a quadro mostra valores perto de 0 m no instante do cruzamento. Não é câmera
baixa: o enquadramento é a maquete em corte (salão em cima, túnel embaixo). Não atravessa terra, piso, barris nem grade.

Close grande (escala ≥ 1,45) só na frase do zombador (b3, 1,49 em "ordens") e na virada/consequência (b11 1,51 em
"caiu", b11b 1,56 nos escavadores, b12 1,46 na grade fechando). O resto fica entre 1,03 e 1,32.

Mudanças desta correção: abertura com Rafael, jarro e Rival no mesmo quadro; janela/muralha agora olhando para baixo
(antes +3°); escuta mais fechada e sem o Prefeito atrás; câmera do Prefeito e do tremor por caminhos sem passar
rente a ninguém; laje a 2,6 m (antes 4,35 m); descida e subida pelo corte por fora; adega olhando mais para baixo.

## Checks (depois da correção)
| teste | resultado |
|---|---|
| check_camspeed | PASS: 19 pares de picos, nenhum abaixo de 10 % (`out/camera.md`) |
| check_contact (filme inteiro) | 0 corpo×objeto, 0 corpo×corpo, 0 pés, 0 locomoção, 0 câmera |
| check_clipping | PASS: câmera 0, cabeças 0, pés 0. Folga mínima da câmera 1,33 m (37,4 s); nenhuma passagem a menos de 1,2 m |
| engine check | PASS (cabeça, rim, pés: máx. 0,00009 px, câmera dos beats) |
| loudness | −14,0 LUFS, pico −1,7 dBTP, música 25 LU abaixo da voz, corta em 42,06 s |

## (b) Frames candidatos de thumbnail (1080x1920 PNG, sem legenda, conferidos a 120 px)
| arquivo | timestamp | beat | o que conta |
|---|---|---|---|
| thumb-1.png | 2,45 s (quadro 74) | 1 gancho | Rafael com a mão erguida pedindo silêncio diante do jarro grande no pedestal, Rival rindo com a taça ao lado |
| thumb-2.png | 10,80 s (quadro 324) | 4 escuta | Rafael com a orelha na boca do jarro, olhos apertados de concentração, sem ninguém competindo |
| thumb-3.png | 38,00 s (quadro 1140) | 11 queda | Rival caído sentado no montinho do túnel, cara de susto, braços erguidos com a taça, escavador ao lado |

Cada um tem a versão de 120 px (`thumb-N-120px.png`); nos três dá para entender a cena em miniatura. Foram renderizados
sem legenda (mesmo quadro do vídeo, sem palavras queimadas). Sujeito principal: thumb-1 ~45 %, thumb-2 ~55 %,
thumb-3 ~48 % da altura.

## O que não mudou
- Voz Luciano, velocidade 1.0, nunca acelerada. A narração atual tem 120 palavras / 44,6 s: na rodada anterior (seu
  "faça da melhor forma") cortei 8 palavras das 128 para caber nos 45 s sem acelerar. Não estiquei a história.
- Elenco fixo, efeitos ElevenLabs (19, um por beat) e mix sem alteração (a atuação não mudou).
- NÃO POSTAR. Render final só com seu ok.

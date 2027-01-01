# Auditoria técnica — 27/12/2026

Cena-teste: `canal/cachalote/bl/auditoria_camara.py` — corte da 1ª câmara (muscular) + dobra + 2ª câmara com líquido digestivo.
Uso: `blender -b -P auditoria_camara.py -- saida.png ALL|NONE|ALL-<ITEM> [spp] [escala]`.
Medição: 405x720, 16 amostras + denoise, Cycles CPU, 2 threads. Cada item medido como ALL menos ele (2 rodadas).
Máquina carregada durante a medição (load ~9,8 em 4 CPUs, com o render da toupeira rodando junto): os tempos absolutos estão inflados, mas as proporções valem.
Prova visual: `testes/auditoria_folha.png` (desligado × ligado, com a diferença de pixels medida).

## 1. Situação nos projetos atuais (antes desta auditoria)

| Item | Configurado? | Onde | Valores |
|---|---|---|---|
| Instanciamento procedural | **Parcial** | `toupeira/bl/mundo_a.py:94` (grama) e pelos da toupeira | partículas tipo cabelo (fios), não instâncias de objeto: grama perto 16.000 fios + 14 filhos interpolados. Instância de objeto só no rato-toupeira guardado (`rato-toupeira/bl/mundo_a.py:316`, 26.000 folhas) |
| PBR com mapas completos | **Parcial** | personagem (`assets/personagem-raio-x.blend`); sala do mosquito (`mosquito/bl/set_mosq.py:155-175`) | pele: 1 mapa (cor 2048 px); camiseta: só normal 2048 px; sala do mosquito: 3 mapas (cor, rugosidade, normal). O resto é material procedural + bump (`toupeira/bl/base.py:32`) |
| Reflexos planares | **Não** (só o reflexo físico normal do Cycles) | — | nenhum material de espelho plano; os brilhos vêm de verniz (coat) e rugosidade |
| Bloom | **Não** | — | nenhum nó de brilho (Glare) em nenhum projeto |
| Luz volumétrica | **Não** nos atuais | só na água do tubarão (`tubarao/bl/tub_world.py:520`) | volume da água, sem feixe de luz |
| Color grading | **Parcial** | `toupeira/bl/base.py:72`, `arrepio/bl/t1_personagem.py:242`, `arrepio/bl/t_pele.py:51` | só a transformação de cor e a exposição: AgX + look Punchy / Medium High Contrast, exposição 0,0 (−0,4 no túnel `toupeira/bl/mundo_d.py:94`). Sem curvas e sem lift/gamma/gain |

## 2. Configurado agora na cena da câmara do cachalote

| Item | Onde no código | Valores | Custo (ALL − item) |
|---|---|---|---|
| INST — instanciamento | `gn_espalha()` | Geometry Nodes: Distribute Points on Faces (Poisson, densidade 70, distância mín. 0,07, só onde a normal z > 0,55) → Instance on Points do bico de lula (escala 1,1–1,7, giro aleatório 0–360°, alinhado à normal); bolhas: Mesh to Volume → Distribute Points in Volume (densidade 1600) → icosfera (raio 0,008–0,026) | **+4,7 s (+17%)** |
| PBR — 5 mapas | `assar_mapas()` + `mat_mucosa()` | cor (sRGB), rugosidade, normal (tangente), altura, AO; 1024 px, sem emenda (ruído 4D em toro), em `bl/tex/`; projeção em caixa com mistura 0,3, Normal Map força 1,0, bump da altura 0,6, AO multiplicando a cor | **+4,8 s (+17%)**, mais 33 s **uma vez só** para assar |
| REFL — reflexo planar | `mat_liquido()` | topo plano do líquido: rugosidade 0,02, Specular IOR Level 0,8, IOR 1,34; ressaltos de brilho 4 (contra 2) | **+1,6 s (+5%)**; na câmera rasante +1,7 s (+4%) |
| BLOOM | compositor | Glare tipo Bloom, qualidade Medium, limiar 2,0, suavidade 0,2, força 0,18, tamanho 0,5 | **≤ 1,4 s**, dentro do ruído da medição (pós-processo) |
| VOL — luz volumétrica | bloco `if 'VOL' in ON` | caixa com Principled Volume: densidade 0,35, anisotropia 0,55; spot de 13° e 4200 W entrando pelo corte; passo do volume 4,0, máx. 256 passos, 0 ressaltos de volume | **+10,0 s (+44%)**, o único item caro |
| CG — color grading | compositor | AgX Medium High Contrast + Lift (1,00; 0,985; 1,02) / Gamma (1,02; 1,0; 0,97) / Gain (1,05; 1,0; 0,95) + curva RGB em S (0,25→0,22; 0,75→0,79; preto 0,02) | **≤ 2 s**, dentro do ruído (pós-processo) |

Total: tudo desligado 16,0 s → tudo ligado 32,9 s por quadro (2,1×). Sem a névoa: ~22,5 s (1,4×).

## 3. Diferença de pixels medida (ligado × desligado, na região do item)

| Item | Diferença média | Pixels que mudam (>6/255) |
|---|---|---|
| INST | 8,1/255 | 19% |
| PBR | 8,8/255 | 36% |
| REFL (câmera rasante) | 5,8/255 | 29% |
| BLOOM | 4,4/255 | 9% |
| VOL | 5,8/255 | 31% |
| CG | 5,6/255 | 15% |

## 4. O que ainda está fraco (honesto)
- **REFL:** o líquido fica límpido (aparecem as bolhas e o fundo), mas o espelho da parede na superfície ainda é fraco. Como o material deixa passar 92% da luz, ele reflete pouco. Para o reflexo ficar nítido, o próximo passo é baixar a transmissão para ~0,6 e a cor de absorção mais densa (custo previsto: o mesmo).
- **VOL:** a névoa aparece (31% dos pixels mudam), mas o feixe ainda não se destaca. Para ficar legível no celular, o feixe precisa de fundo mais escuro atrás. Como é o item mais caro (+44%), a proposta é usar só nos beats 6 e 7 (dentro da câmara), e não no vídeo inteiro.
- **Bloom:** sutil de propósito (9% dos pixels). Na 1ª versão (limiar 1,0, força 0,35) lavava a cena e apagava os bicos, por isso foi corrigido.

## 5. Para o render final (720x1280, 11 amostras)
Estimativa por proporção: cerca de 2,1× o tempo do quadro sem os itens com tudo ligado, ou 1,4× sem a névoa.

# Personagem fixo do Raio-X Curioso — relatório dos quadros de teste

**Arquivo do personagem:** `assets/personagem-raio-x.blend` (texturas empacotadas). Ele é gerado uma vez só por `canal/personagem/build_personagem.py` e depois reaproveitado, sem gerar de novo.
**Quadros de teste:** `canal/personagem/render_testes.py`, que só abre o .blend e monta luz, câmera e cena.
**Ferramenta:** MPFB **2.0.18** (MakeHuman para Blender), instalado pelo repositório oficial de extensões do Blender, no Blender 5.2.6 LTS, render Cycles. Não usei asset baixado de fora nem Mixamo.

## O que veio pronto do MPFB
- Corpo humano base masculino com os controles do MakeHuman:
  - idade ~32 anos;
  - mistura de etnias para pele morena clara;
  - rosto um pouco quadrado, queixo e pescoço mais largos;
  - altura de ~1,79 m.
- Rig "default" completo, com 3 ossos por dedo nos 10 dedos (30 ossos de dedo).
- Olhos, sobrancelha (eyebrow001), cílios, dentes e língua.
- Roupa male_casualsuit06 (camiseta e calça) e tênis shoes05.
- 35 shape keys de expressão facial (padrão ARKit).

## O que foi ajustado à mão (por código)
- **Pele:** material próprio, por cima da textura do MPFB:
  - tom moreno claro, poros em relevo;
  - subsurface fino;
  - rugas da testa que aparecem quando as sobrancelhas sobem.
- **Cabelo crespo com degradê e barba rala aparada:** feitos fio a fio (referência enviada pelo Bruno, 27/12).
  - Cabelo: ~130 mil fios em espiral fechada, ~1 cm no topo, degradê nas laterais e na nuca. Barba: ~2–4,5 mm, rala (a pele aparece entre os fios), bigode ligado à barba, linha da bochecha reta, lábios sem nenhum pelo (nenhum fio a menos de 1 mm do lábio).
  - A pele fica um pouco mais escura embaixo da barba, como na pele de verdade.
  - Os fios acompanham a pele: quando a boca abre, a barba vai junto.
- **Mão (item crítico):**
  - unhas nas 10 pontas: placa 0,3 mm acima da pele, rosada, com borda livre clara e brilho próprio;
  - digitais em relevo na polpa dos 10 dedos, com cristas a cada ~0,47 mm (a medida real fica entre 0,4 e 0,5 mm);
  - mão aberta e mão fechada feitas com os ossos dos dedos.
- **Roupa:** camiseta lisa cinza-azulada sem logo, calça jeans escura e tênis claro.
- **Sola apoiada no chão:** o MPFB deixava a sola do tênis 25,6 mm abaixo do chão. Corrigi, e agora a sola fica a 0,3 mm do chão.
- **Expressões salvas no arquivo:**
  - neutro;
  - dor/surpresa: sobrancelhas no alto, olhos arregalados, boca aberta;
  - alívio: meio sorriso, olhos relaxados.
  - Não fiz quadro de teste do alívio, porque não estava entre os 5 pedidos.

## Quadros (1080x1920, Cycles, 96 amostras + denoise)
| # | Arquivo | O que mostra |
|---|---|---|
| 1 | `testes/rosto_frente.png`, `testes/rosto_perfil.png` | Rosto de frente e de perfil, luz neutra |
| 2 | `testes/mao_palma_aberta.png`, `mao_palma_fechada.png`, `mao_dorso_aberta.png`, `mao_dorso_fechada.png` | Mão direita aberta e fechada, palma e dorso |
| 3 | `testes/espinho.png` | Indicador com espinho de limoeiro encostando e entrando |
| 4 | `testes/corpo_limoeiro.png` | Corpo inteiro ao lado de um limoeiro simples, câmera a 2,8 m, 23° para baixo |
| 5 | `testes/dor.png` | Expressão de dor/surpresa em close |

## Quadro do espinho — contato (Seção 14)
Relatório completo em `testes/contato_espinho.md`.
- A polpa do dedo cede 1,8 mm no eixo do espinho, formando uma covinha cônica de ~4,5 mm de raio. Em volta, a pele estufa de leve, até 0,25 mm.
- A ponta do espinho entra 0,4 mm além da pele já afundada. Só os 2,5 mm finais do espinho foram liberados no teste.
- O resto do espinho, o galho e a folha ficam com 0,0 mm dentro da pele.
- Nenhum ponto do espinho fica no ar sem tocar a pele, e a câmera fica fora de qualquer geometria.
- O espinho é reto e cônico, de 16 mm, verde na base e pardo na ponta. Ele sai de um galho verde com casca texturizada; os espinhos do limoeiro nascem na axila das folhas.

## Corpo inteiro — contato
Relatório em `testes/contato_corpo_limoeiro.md`.
- A sola fica a 0,3 mm do chão: o pé não afunda e não flutua.
- O corpo fica a 281 mm da copa e não encosta no tronco.
- O limoeiro tem ~2,4 m, ~4.500 folhas elípticas brilhantes e 26 limões.

## Brilho em 50% (Seção 14)
Todos os quadros ficam abaixo de 11% de pixels quase pretos; o pior é o corpo inteiro, com 7,07%. O perfil saiu primeiro com 15,3% e tinha o rosto colado na borda. Reenquadrei e pus luz no lado da câmera: agora está em 2,11%. Tabela em `testes/brilho50.md`; folha com os 9 quadros em `testes/folha_quadros.jpg`.

## Limitações (honestas)
- **Pele entre os fios:** a pele clara deixa a barba um pouco castanha de perto e um tom alaranjado embaixo do degradê, atrás da orelha. O Bruno preferiu manter a pele atual (27/12).
- **APROVADO pelo Bruno em 27/12/2026:** "O personagem está bom do jeito que está." Não mudar o personagem sem o ok dele.
- **Fios na expressão:** os fios seguem o deslocamento da pele, mas não giram junto com ela. Isso só aparece em rotações grandes da cabeça; nas expressões e poses de teste não aparece.
- **Mão fechada:** o punho vem dos ossos do MPFB, e a malha base não tem dobras de pele nos nós dos dedos. As juntas dobram certo, mas as rugas dos nós são só textura.
- **Covinha do espinho:** é uma deformação feita no Geometry Nodes, posicionada no quadro. Para animar a entrada do espinho, a mesma deformação ganha uma chave de profundidade quadro a quadro.
- **Folha do limoeiro:** fica fora do quadro do espinho. O limoeiro aparece inteiro no quadro do corpo.

# Medição da referência (espinho no volante, 60,2 s, 720x1280, 30 fps)

Só números; nenhum quadro da referência entra no repositório. Scripts em scratchpad (`medir/camera.py`, `medir/cortes.py`, `medir/solve.py`).

## 1. Como a câmera funciona (vídeo inteiro, fluxo óptico quadro a quadro, em px da tela 1080)
| Medida | Referência |
|---|---|
| Cortes secos | 6 em 60 s (f810, 839, 874, 969, 1339, 1364) |
| Planos lentos | 28, duração média 1,4 s (mediana 1,0 s; o maior 5,0 s) |
| Movimento no plano lento | fluxo mediano 2,8 px/quadro; aproximação de 0,9 ‰ por quadro (mais rápida no herói: até 15 ‰/f) |
| Viagens de câmera entre planos | 27, duração mediana 0,7 s; fluxo mediano 23 px/quadro, aproximação/afastamento de 20 a 65 ‰ por quadro |
| Rolagem (roll) | quase nula: |mediana| ≤ 0,7° |
| Exemplo 8,5→9,3 s | desliza para a direita pela calçada, passa o chefe e o carro e entra no carro |
| Exemplo 30,2→31,3 s | afasta do chefe na janela do escritório, desce pela fachada e revela a multidão na porta |

**Regra para o nosso:** um plano lento de ~1-2 s com aproximação lenta, ligado ao próximo por uma viagem rápida de ~0,7 s (no mesmo lugar ou atravessando para o próximo); corte seco só onde a referência corta (≈ 6).

## 2. Espaçamento no quadro dos 8,5 s (câmera resolvida por mínimos quadrados, erro médio ~7 px em 540x960)
| Medida | Referência | Antes no nosso |
|---|---|---|
| Lente (campo vertical) | **43°** | 70° |
| Altura da câmera | **1,24 m** (abaixo da cabeça do chefe), olhando 4° para cima | 0,95-1,9 m |
| Câmera → chefe | **4,9 m** | 3,2-4,1 m |
| Câmera → poste das placas | 6,0 m | — |
| Poste → chefe | 1,5 m para a esquerda e 0,6 m mais longe da câmera | ao lado |
| Chefe → meio-fio | 0,25 m (de pé na beira da calçada) | 0,3 m |
| Carro vermelho | na rua, lateral a ~0,6 m do chefe, à direita e mais perto da câmera | longe |
| Carro verde | ~11 m atrás do chefe, no meio da rua, de traseira | 9 m |
| Altura do chefe na tela (com quepe) | 43 % da altura do quadro, pés a 87 % | 30 % |
| Placas no poste (altura do centro) | 3,7 m · 3,0 (de costas) · 2,3 · 1,75 (TODOS) · 1,35 (POR FAVOR); uma PARE inclinada 1 m à direita, na altura da cabeça | igual, menos a inclinada |

## 3. Proporção do chefe na referência (8,5 s, altura total com quepe = 556 px)
Cabeça + quepe 28 % · corpo (colete) 25 % · pernas 47 %. Sem o quepe, a cabeça é 24 % da altura.

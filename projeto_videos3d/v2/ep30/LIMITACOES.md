# V30 "O carteiro e a pedra" — limitações e decisões (em andamento)

Mundo: `teste_xavier/src/videos/carteiro/` (composição `CarteiroShort`). Arquivos do episódio: `f30.ts` (tempos, planos, câmera), `cast30.ts` (personagens), `world30.ts` (cenários e luz), `Carteiro.tsx` (pós).

## Cenários
- A: estrada de terra, muros de pedra seca, colinas e vilarejo (cenas 1, 2, 5, 6, 8).
- B: jardim do carteiro; o palácio sobe em 3 etapas (cenas 3, 7, 9, 10, 11).
- C: interior da casa (cena 4).
- D: cemitério com o túmulo (cena 12).
- Texturas e HDRIs CC0 do Poly Haven ficam em `teste_xavier/public/carteiro/ph/` (fora do git, como nos outros episódios):
  - HDRIs: `qwantani_dusk_2_puresky`, `kloofendal_48d_partly_cloudy_puresky`, `qwantani_night_puresky`;
  - texturas: `gravel_road`, `aerial_grass_rock`, `stone_wall`, `castle_wall_slates`, `rock_face_03`, `clay_roof_tiles_02`, `wood_table_001`, `brown_planks_09`.

## Decisões
- O Palais Idéal é uma interpretação estilizada, não uma réplica: corpo em dois andares, fachada orgânica, arcada, três torres de topo bulboso e dois "gigantes" na frente. Não tem placa nem logo.
- Os cartões-postais são desenhos genéricos em sépia (templo, mesquita, castelo). A palavra "Lego" só está na narração; na tela há blocos genéricos de pedra.
- Personagens sempre de frente; de costas (nuca) só na cena 4 (por cima do ombro) e na 6b (cesto nas costas).
- O sol de todos os cenários segue o azimute dos HDRIs de entardecer e dia (são quase iguais). O jardim B foi girado para o sol ficar atrás da câmera, de lado, e a fachada do palácio sair dourada.
- Cena 5 (cartão A/B): é a cena 1 parada em 3,4 s, com órbita lenta e foco no infinito (o 3D perto borra).

## Testes
- Cenas 1 e 9 aprovadas na luz (brilho 50%) em 05/12/2026, após 3 correções:
  - tropeço com os braços se equilibrando;
  - pedra nova clara na cena 9;
  - disco do sol e céu mais baixo na cena 1.
- A mancha amarela borrada no canto inferior esquerdo do primeiro quadro (0,5 s) ainda não foi identificada.
- Cenas 2 a 12 montadas e testadas (folhas `testes/v30_teste_cenas2a7_brilho50.jpg` e `testes/v30_teste_cenas8a12_brilho50.jpg`), aguardando aprovação. Últimos ajustes:
  - câmera da cena 4 mais alta e mais longe (a nuca ocupava metade da tela);
  - giro da cena 7 termina antes, com o carteiro no centro;
  - cena 10a mais aberta (o chapéu saía da tela);
  - fim do crepúsculo (cena 8) com mais preenchimento azul e lua: o quase preto caiu de 55% para 26%. A cena 9 não muda.
- Todas as cenas ficam acima de média 37 e abaixo de 35% de quase preto no brilho 50%.
- Cenas 2 a 12 aprovadas em 06/12/2026, com um pedido: mais contraste no palácio de sonho da cena 3. Antes ele era um véu claro, aditivo e chapado. Agora usa o próprio material de pedra, iluminado, a 42% de opacidade: mantém a textura e o contraste, e a casa continua aparecendo através dele. Folha: `testes/v30_teste_cena3_brilho50_v2.jpg`.
- Cena 1 refeita para a folha final do gancho: `testes/v30_teste_cena1_gancho_brilho50.jpg`. A mancha amarela borrada no chão (0,5 s) é sol baixo passando por uma falha do muro e caindo na estrada, perto da câmera e fora de foco. É luz da cena, não defeito.
- Teste de câmera (`teste_xavier/src/videos/carteiro/camtest30.ts`, saída em `testes/v30_teste_camera.txt`): a câmera está em movimento em 100% dos quadros e nenhum trecho fica parado. A menor velocidade é 0,083 m/s, na cena 10a.

## Render final e pente fino (06/12/2026)
- Render final 1080x1920 nativo, 1.890 quadros em 6 lotes, sem falha. QC técnico: 63,0 s, H.264/AAC, 30 fps, −14,1 LUFS, pico −1,5 dBFS, narração com 0 ms de atraso, sem cena preta ou congelada.
- Pente fino (1 quadro a cada 10, no MP4): aos 4,3 s a câmera da cena 2 atravessava o tronco de uma árvore da direita (8 quadros quase pretos). Corrigido tirando só as árvores no caminho da câmera (filtro depois do sorteio, nenhum outro objeto muda de lugar); cena 2 refeita (quadros 105-191), vídeo remontado e QC repetido: passou.
- Capa: quadro 1460 (palácio pronto); texto subiu para y 1000/1155 para não cobrir o carteiro.

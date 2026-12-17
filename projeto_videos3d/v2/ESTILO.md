# Estilo visual — padrão a partir do vídeo 08

Aprovado pelo usuário em 2026-11-15, depois do teste no plano A4 do vídeo 07 (`v2/ep07/out/comparacao_estilo2_A4.mp4`).
Código: `v2/lib/style2.py`. Nos episódios novos, o `render.py` liga o estilo com `os.environ.setdefault('STYLE2', '1')`.
O vídeo 07 continua como foi entregue: lá o estilo só liga com `STYLE2=1`.

## 1. Câmera viva
- A câmera nunca fica parada: tem uma deriva leve contínua (`cam_fx`, drift 3,5 cm).
- Chicote (whip) na entrada (0,20 s) e na saída (0,13 s) de cada plano, com desfoque de movimento. Para desligar num plano: `shot.whip = False`.
- Aproximação rápida nas palavras-chave: `shot.push = (t, ...)` (zoom de +16% em 0,2 s).

## 2. Snap nas poses
- As poses entram em cerca de 5 quadros, passando um pouco do ponto (`pose_seq` com `ease_out_back`).
- O rosto troca junto com a pose.
- O personagem respira e mexe a cabeça o tempo todo: nunca congela.
- Nas cenas de dados (painéis, gráficos), o snap fica só no personagem, para não atrapalhar a leitura.

## 3. Acabamento em camadas (compositor, `finish`)
- Brilho nas luzes (glare fog glow), profundidade de campo pelo canal Z com foco no personagem, correção de cor (sombras frias, luzes quentes), leve aberração de lente e vinheta.
- Isso se soma ao que cada cena já tem: névoa, partículas e iluminação.

## Custo
- No teste, o render ficou cerca de 27% mais lento (1967 s contra 1546 s no plano A4), quase tudo por causa do desfoque de movimento.
- Se o prazo apertar, deixar o desfoque de movimento só nos planos com chicote.

## 4. Formato 9:16 e zonas seguras (vale a partir do vídeo 09)
- Tudo é feito para 9:16, que é o formato de envio para TikTok, Reels e Shorts. O vídeo final sai em 1080x1920 (render nativo de 720x1280 ampliado, declarado como ampliação), e a thumbnail sai em 1080x1920.
- As zonas seguras valem para a tela de 1080x1920:
  - topo: as abas do aplicativo ocupam o alto da tela; texto e gráfico começam em y ≥ 230;
  - direita: os botões (curtir, comentar, compartilhar) ficam da metade para baixo; abaixo de y = 600, nada importante passa de x = 930;
  - embaixo: o nome e a descrição do post ficam a partir de ~1550; a legenda fica em ~1270–1360 e as notas de fonte em ~1420–1470 (`captions.py`, `SAFE916`);
  - motion graphics (vídeo 10 em diante): `SAFE` em `v2/ep10/mograph.py`, com gráficos entre y 230 e 1180.
- O QC confere 1080x1920 (`size_1080x1920`).

## 5. Melhoria contínua do visual (pedido do usuário em 17/11)
- A cada vídeo, subir um degrau nos gráficos e nas texturas, sem quebrar o que já funciona e medindo o custo no render.
- Vídeo 10: acabamento procedural em `v2/ep10/scene.py` (`acabamento`, `piso_brilhante`, `luzes_recorte`): metal escovado, papel com fibra, papelão, pintura com variação de brilho, piso escuro brilhante com grade luminosa que some nas bordas e recortes ciano/laranja. Custo medido: cerca de +10% por quadro. Dá para desligar com `ACAB=0`.

## 6. Camada de tensão / suspense (desde 17/11/2026; v2 com impactos em camadas, riser de Shepard, whoosh nos cortes, zumbido, queda de energia e falha digital)

Todo vídeo em produção ganha uma camada sonora de tensão, original e sintetizada (`v2/lib/tensao.py`), com deixas por episódio em
`v2/epXX/tensao_cfg.py` presas aos tempos da narração: drone grave, pulso, relógio, coração, cluster agudo, subida (riser) antes das
revelações, braam nos números fortes e "queda" para o silêncio. Ela entra no leito de efeitos + música e é abaixada pela voz
(sidechain), então a narração continua intacta e na frente. Peso padrão 0,75 (`W_TENSAO`). Sem `out/tensao.wav`, a montagem é a antiga.

## 7. CTA obrigatório no fim da narração

Todo roteiro termina com CTA falado: pedido de inscrição/seguir + gancho para o próximo ("…e fica atento para o próximo. E se..."),
ou um pedido de comentário. Em vídeo com produto de afiliado, a frase do produto ("o que aparece no vídeo está no link da bio")
vem logo antes e o CTA de inscrição fecha o vídeo. Manter curto (≤ 5 s).

## 8. Referência aprovada: vídeo 10 (impostos), "o melhor até agora" (usuário, 17/11/2026)
O que fez funcionar, a repetir:
- Um corte por ideia, preso à palavra-chave da narração (15 planos em 64 s, nenhum com mais de 6 s).
- Número grande na tela no exato momento em que é falado (5 MESES, 1/3, 43%, 2022, R$ 6,49) com a fonte em nota pequena.
- Objeto 3D simples e legível como metáfora de cada dado (cofre, cadeado, pizza, bomba de gasolina, balança, café).
- Match cuts entre objetos (bomba → cofre) e câmera sempre em movimento.
- Final em loop com o começo (o café) + pergunta para comentar.

## 9. Efeitos sonoros com presença (pedido do usuário após o vídeo 11)
- Diagnóstico da v1 do vídeo 11: os efeitos ficavam 30–50 dB abaixo da voz, porque eram abaixados junto com a música sempre que havia fala. Quase não se ouviam.
- Regra: efeitos num canal próprio (`SFX_BUS = (ganho, razão)` no `plan.py`; no vídeo 11, `(2.0, 2)`), com ducking leve. Música e tensão continuam no leito abaixado.
- Alvo, medido no trecho do evento, depois do ducking: efeitos de ação (apagar, encaixe, impacto de título, trovão) de −2 a −10 dB da voz; ambientes (chuva, grilos, geladeira) de −12 a −20 dB. Nada acima da voz.
- Camadas mínimas por vídeo: swish em todo corte, whoosh + impacto grave em todo título/número grande, um ambiente por cenário, e "power down/up" ou equivalente nas viradas da história.
- Medir sempre (efeito isolado passando pela mesma cadeia × voz) antes de declarar pronto. O QC da narração (correlação ≥ 0,9) garante que a voz continua clara.

## 10. Padrão 3D atual, para todos os temas e projetos novos (pedido do usuário em 27/11/2026)
Vale para todo vídeo novo, de qualquer série ou tema. Referências: vídeo 21 (A Chave Ep. 1) e vídeo 122 v3 (The Key Ep. 2).
Motor: Remotion + three.js (skill Xavier), render nativo em 1080x1920. Nunca declarar nativo quando for ampliação.

**Câmera contínua (a regra que o 122 v1 quebrou)**
- Uma câmera só, do quadro 0 até a escolha ou o CTA: spline Catmull-Rom com a mira interpolada por ângulo (`spline()` no `story.ts`). Ela vai de uma cena para a outra atravessando o cenário: gira em volta, corre junto, sobe em grua, passa por portas.
- Corte seco só onde a história pula de lugar ou de tempo e não há caminho físico, e no loop final (que volta ao quadro 0).
- Cenários ligados de verdade. Se a história entra numa casa, o interior fica atrás da porta real e a fachada tem o vão. Nada de interior montado longe e trocado num corte.
- Personagens, objetos e luzes seguem o TEMPO do vídeo, não o plano. Ninguém some, pula de lugar ou muda de luz numa troca de plano invisível. Luz da lua ou do sol fixa no mundo.
- Simular a câmera quadro a quadro antes do render (como `simcam.py`):
  - giro ≤ 4°/quadro em cena calma e ≤ 5,5°/quadro em cena de ação;
  - nada de atravessar parede, porta, degrau ou personagem;
  - checar a velocidade.
- A câmera nunca fica parada: o QC reprova trechos congelados de 0,5 s ou mais.

**Textura, luz e acabamento (o nível do piloto e do vídeo 21, sem regredir)**
- Superfícies com textura HD procedural: asfalto e calçada com rachadura e brilho, fachadas `facadeHD` com relevo (janelas, cornija, soleira), piso de pedra ou madeira `stoneHD`, telhado. Nada de cor chapada onde se vê de perto.
- **Natureza e terreno no mesmo nível do asfalto** (pedido do usuário após o vídeo 22): grama, terra e madeira de ponte usam o `terrain.ts` (no motor `fantasma/`; copiar para o motor do vídeo novo):
  - `grassHD2`: ladrilho de 4 m em 2048 px (512 px/m), lâminas em 3 camadas, trevo, terra entre as lâminas, folhas secas, flores, pedrinhas, com bumpMap.
  - `dirtHD2`: sulcos de roda com marca de pneu, crista com capim, grama invadindo as bordas, pedrinhas com sombra, rachaduras, com bumpMap. O u segue o caminho, para os sulcos acompanharem a estrada.
  - `groundVary()`: manchas de cor pelo x,z do mundo (6 m e 20 m), para não aparecer a repetição do ladrilho de longe.
  - `tufts()`: tufos de capim 3D perto do caminho da câmera, sem contorno toon e com frente e verso como faces próprias (com DoubleSide o verso fica azul-escuro).
  - `plankDeck()` e `ropeRail()`: ponte e deck com tábuas separadas (vão de 2,5 cm, pequeno desalinho), vigas e corda, sem contorno toon (o contorno em cada tábua listra tudo).
  - Regra geral: no mínimo ~400 px por metro em qualquer chão que a câmera vê a menos de 5 m. Conferir sempre em recorte de resolução cheia, não na miniatura.
- Luz com fonte real no cenário: postes, lanterna do celular, luz de janela, luz embaixo da porta, lua. Sombras ligadas. Brilho nas lâmpadas (bloom).
- Profundidade de campo que acompanha a mira da câmera. Contorno toon (ink) e grade de cor por preset de luz.
- Personagens 2D toon no mundo 3D, com desenho de frente ou de lado escolhido pelo ângulo da câmera (`viewOf`), piscadas, expressão trocando na palavra e objeto na mão.
- Legenda de 1 palavra, Poppins, amarelo. Selo da série com fade, sem texto no quadro 0.
- A cada vídeo, subir um degrau no visual (§5) sem quebrar o que funciona.

**Antes de declarar pronto**
- Quadros de teste nos momentos-chave e varredura de todos os quadros (em branco, saltos).
- QC 15/15, mixagem medida (§9) e emenda do loop.
- Conferir também se a câmera seguiu esta seção: contar os cortes. O único corte esperado é o do loop.

A §8 ("um corte por ideia") vale para vídeos de dados com motion graphics. Nas histórias em 3D vale esta seção.

## 11. Câmera com motivo e física conferida (pedido do usuário após o vídeo 22, 29/11/2026)
Vale para todos os vídeos novos, junto com a §10.

**A câmera sempre segue alguém ou alguma coisa**
- Cada movimento tem um motivo visível: seguir um personagem que anda, seguir um objeto (o tanque sendo carregado, um bilhete passando de mão em mão, o som saindo do alto-falante), ou revelar o que a narração acabou de dizer.
- Transição entre cenas = **passagem de bastão**: um personagem da cena A sai andando (ou um objeto viaja) até a cena B, e a câmera vai junto até achar o próximo assunto. Nada de corte seco e nada de câmera viajando sozinha sobre grama, água ou céu vazio.
- Proibido: trecho com mais de ~1 s sem assunto no quadro (no 22: 14–15 s grama vazia, 24–25 s campo vazio, 46–48 s grama, 52–58 s só rio e árvores); giro sem motivo; passar raspando em objeto que tapa a tela (cavalete aos 10 s, parede da barraca aos 42 s).
- Plano de câmera escrito como tabela "tempo → quem a câmera segue → para onde ele vai", antes das chaves da spline.

**Física: o que conferir em todo vídeo (nos quadros, não supor)**
- *Contato*: pés no chão (sombra de contato sob os pés), rodas e esteiras encostando no chão, objeto carregado encostando nas mãos. Erro do 22: o tanque levantado (28–31 s) flutua ~1 m acima das mãos, e os soldados estão com as mãos na cabeça, não segurando.
- *Andar*: o desenho do corpo segue a direção do movimento. Personagem andando usa `viewOf(cam, x, z, dx, dz)` (frente, lado ou espelhado pelo ângulo real da câmera), nunca uma vista fixa. Erro do 22: na ponte (63–64 s) a vista de lado ficou fixa (`side: true, mirror: false`) e eles pareciam andar de lado.
- *Acessório preso ao corpo*: medalha, crachá, objeto na roupa são desenhados NO cartão do personagem (dentro do `bodyFront`), não como efeito solto na frente dele. Erro do 22: a medalha era um efeito a 0,25 m na frente do corpo e, com a paralaxe da câmera, saía para fora do peito.
- *Luz e sombra*: todas as sombras do mesmo lado, saindo da fonte de luz real (sol, lua, lâmpada). Personagem dentro de uma área de sombra fica mais escuro, como o chão. Erro provável do 22: aos 65–69 s os veteranos estão sobre o chão na sombra (azul-violeta) mas aparecem iluminados.
- *Escala e peso*: objetos pesados se movem devagar e têm reação (o tanque inflável é leve, pode balançar; o de verdade, não). Ninguém atravessa ninguém.
- Os quadros de teste passam por esta lista, e o resultado vai para o `LIMITACOES.md` do episódio.

## 12. Convite para se inscrever dentro do cenário (sugestão do usuário, 29/11/2026)
- Todo vídeo novo tem um convite discreto para se inscrever **como objeto do próprio mundo**, não como sobreposição: placa de madeira pintada, cartaz na parede, letreiro de loja, adesivo num poste, tela de celular etc., no estilo e na época do cenário.
- Texto curto: "INSCREVA-SE" (canal em inglês: "SUBSCRIBE"), em Poppins, amarelo da identidade, com um sino desenhado. Sem logo do YouTube.
- Fica no fundo, pequeno (cerca de 1/4 da largura do quadro), desfocado pelo DOF, num lugar que a câmera já mostra nos primeiros segundos. Nunca na frente do personagem ou do objeto que a câmera segue, nunca na capa.
- Conferir nos quadros de teste se a placa aparece de verdade (não atrás de porta ou personagem). No vídeo 23 a primeira posição caiu atrás do arco da porta e foi corrigida.
- V23: placa de madeira com ganchos de ferro na parede do moinho, entre a porta e a viga (`world23.ts`, "placa pintada"), visível de ~4 s a ~11 s.

## 13. Pente fino obrigatório (antes do render e antes da entrega)
Pedido do usuário (30/11/2026): "Está ficando muitas pontas soltas". O V23 saiu com o telhado transparente visto de cima, 10 s de
close colado no bastão e 1 s de céu vazio, porque só os trechos alterados foram conferidos.
1. **Antes do render:** quadros de teste do vídeo inteiro, 1 a cada 10 quadros (1/3 s), em folhas numeradas. Não só o trecho mudado.
2. **Depois do render, antes de entregar:** as mesmas folhas, com os quadros finais.
3. Em cada folha, conferir e anotar:
   - superfícies vistas dos dois lados: telhados, paredes, pisos e tetos (face única some vista por trás);
   - nada transparente, faltando ou piscando; bordas de cartões (fogo, fumaça) invisíveis;
   - câmera nunca dentro de objeto ou cabeça; nenhum quadro de tela cheia de parede, tábua ou céu vazio (§11: sempre há um sujeito);
   - closes: personagem e objeto inteiros o bastante para ler a ação; nenhum close parado por mais de ~4 s;
   - contato com chão e mãos, direção do andar, sombras e luz coerentes.
   - **nada atravessa nada** (pedido do usuário após o V24, 01/12/2026: personagens atravessando obstáculos). Para cada personagem, listar os objetos que ele toca ou de que chega perto (escada, telhado, carrinho e alças, biela e rodas, poste, banco, parede, trem) e conferir, quadro a quadro nesses trechos, que nenhum pedaço de objeto passa por dentro do corpo e que os pés estão sobre o piso certo, não dentro do telhado ou do trilho.
4. Folhas grandes o bastante para ver contato: miniatura de no mínimo 360x640 (4 por linha), não 180x320. Nos trechos com personagem perto de objeto, uma folha extra em tamanho cheio (1 a cada 5 quadros).
5. Conferência numérica antes do render: medir a distância entre o cartão de cada personagem (largura do corpo, mãos incluídas) e a caixa de cada objeto próximo, ao longo do tempo todo. Qualquer valor menor que zero é atravessamento e se corrige antes de qualquer quadro de teste. O `no_collision` do `qc.py` só mede o vídeo 01 (nos outros é `n/a`): não vale como prova.
6. Corrigir tudo que foi anotado, gerar as folhas de novo e só então renderizar ou entregar. Registrar no `LIMITACOES.md`.

## 14. Visual realista (pedido do usuário no V27, 02/12/2026; referência: os carros e a estrada do canal BruuunoBC)
O modelo a seguir é o V27 ("Vire à direita"). O personagem continua desenhado (cartão 3D toon, Poppins, amarelo); o mundo é realista.
- **Objetos principais modelados no Blender** (script em `blender/`, exportado em GLB): carroceria por seções + subdivisão, vãos por booleana, peças separadas (faróis, grade, retrovisores, rodas). Nada de caixa primitiva no que aparece de perto.
- **Materiais PBR**: pintura com verniz (MeshPhysical clearcoat), cromados metálicos, pneu fosco, vidro com reflexo. Reflexo e luz ambiente por HDRI do Poly Haven (CC0), por exemplo `narrow_moonlit_road`.
- **Chão e asfalto com textura de foto** (Poly Haven 1k: cor + normal + rugosidade), com as faixas pintadas por cima.
- **Vegetação**: modelos completos do Poly Haven renderizados no Blender como "impostores" (PNG com alfa) e postos em planos cruzados instanciados (`blender/impostor27.py`). Nunca decimar folhas: a redução de malha arranca troncos e copas.
- **Contorno de tinta só no personagem**: o mundo realista vai na camada NOINK.
- **Céu**: céu próprio, controlado (lua, estrelas); o HDRI fica só para reflexos e luz ambiente (o céu HDRI estoura no horizonte).
- Assets pesados ficam fora do git (`public/gps/ph/`), com o script que os baixa. Verificar o tamanho antes de copiar: um modelo de árvore tinha 914 MB.

## 15. Personagens com volume, sempre de frente (pedido do usuário no V29, 05/12/2026)
- **Nunca o rosto de perfil do personagem principal** (no V28 o rosto de lado não agradou; não refazer o vídeo, só não repetir). O cartão fica de frente (`side: false`); visto por trás, a nuca (`back`). Se o plano pedir perfil, mudar a câmera, não o desenho.
- **2D com aspectos 3D (profundidade)**: o personagem continua desenhado, mas com volume pintado por cima do preenchimento, dentro do contorno (`Pen.volume` e `Pen.occlude` em `toon.ts`, chave `VOLUME`):
  sombra própria mais funda no lado longe da luz, luz rebatida fria na borda escura, brilho especular suave do lado da luz (mais forte no cabelo), fio de luz de recorte na borda acesa e a sombra de contato da cabeça no peito.
- Conferir nos quadros de teste que o rosto continua limpo (olhos e boca legíveis) e que o volume acompanha o lado da luz da cena.
- **Ajuste pela referência Ricks Clips (05/12/2026, 3 Shorts de 1,2 a 1,8 mi de views):** o 3D deles vem do mundo e da luz, não de sombra no rosto.
  - Rosto **chapado e limpo**: sem a camada de volume na pele do rosto; o degradê do shader na cabeça fica no máximo em 12 % (`cardshade.ts`, era 40 %). O volume fica no corpo e no cabelo.
  - O personagem **faz sombra de verdade** no cenário (cartão com `castShadow`) e tem **sombra de contato** no chão quando está em pé (`blob`).
  - **Luz própria no personagem**: dentro de carro, casa ou à noite o cartão não cai abaixo de ~93 % (`uCharShade`), para o desenho nunca ficar no escuro.
  - Plano médio com o corpo inteiro e 2 a 3 personagens interagindo sempre que a história permitir.
  - Mantemos o nosso: cenário realista (§14) e pele com cor.

## 16. Física de contato + qualidade visual (regra permanente do Bruno, 17/12/2026, dois canais)

Ver `projeto_videos3d/REGRA_FISICA_CONTATO_E_QUALIDADE.md` e CLAUDE.md §15. Resumo para o pipeline: cápsula de colisão no corpo do cartão (tronco, cabeça, mãos, pés) contra caixas de tudo que ele possa encostar e contra os outros personagens; teste automático quadro a quadro antes da prévia, reprova acima de 2 cm, relatório (maior penetração e segundo) junto da prévia. Sentado = cartão na beira da frente do assento (quadril sobre a almofada, pernas na frente dela), girando para a câmera no máximo 24° fora da frente do assento. Personagens lado a lado não se tocam nem ficam no mesmo plano. Qualidade: PBR + HDRI, fill colorido, contorno, noite legível, denoise; quadro de comparação em qualidade cheia aprovado antes do render final.

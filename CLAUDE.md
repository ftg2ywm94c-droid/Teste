# Projeto E se? (animation-engine)

> **SESSÃO NOVA: reaplicar o patch do vidro translúcido na engine antes de qualquer render**
> (`cd /home/user/nocodehack/animation-engine && git apply /home/user/Teste/tools/engine-patches/vidro-translucido.patch`;
> conferir com `git status`: `engine/renderer/__init__.py` e `model.frag.glsl` modificados). Sem ele, cenas com
> `scene.glass` (Freou sozinho e todo veículo novo) saem sem vidro. Detalhes em `tools/engine-patches/README.md`.

> **REGRAS TRAVADAS:** todas as regras e melhorias deste arquivo (e o registro em `docs/registro-melhorias.md`)
> só mudam com o ok do Bruno. Não alterar, remover nem flexibilizar sem pedir antes; pedido novo entra no registro.

## VOZ FIXA DO E SE?
- Nome: Luciano - Animado e Dinâmico (ElevenLabs, voz profissional da biblioteca, pt-BR)
- voice_id: FOhTvAmqIK234DPck9zT
- Velocidade: normal (1.0). Nunca acelerar a voz: se a narração passar do alvo, cortar texto.
- Nunca trocar esta voz. Se ela estiver indisponível, parar e avisar o Bruno.
- Modelo: eleven_multilingual_v2. Ritmo medido: ~2,84 palavras/s.
- A chave do ElevenLabs nunca aparece no repositório nem no chat (é injetada pelo ambiente).

## Regras de produção
- Placa do hotel em português: "SILÊNCIO".
- Gerar voz só depois da aprovação do texto (créditos limitados).
- Render em etapas: rascunho 540x960 completo para pente fino; prévia 1080x1920 só após aprovação; final só com aprovação.
- Legendas palavra a palavra na faixa inferior, nunca sobre rosto/corpo.
- Calibração privada: NÃO POSTAR nada.

## FERRAMENTAS OFICIAIS
- animation-engine (skill) + Blender 5.2.6 LTS são as ferramentas oficiais do projeto (decisão do Bruno, 19/12/2026).
- cartoon-shorts-kit está fora do projeto: não procurar, não instalar, não usar.
- Personagens de "Ele pagou caro pra perder": iguais aos do vídeo da vila do silêncio (bonecos da engine, `engine.characters`),
  decisão do Bruno de 19/12/2026 que substitui o personagem 2D chapado do brief. Rafael = figurino "waiter" (camisa clara,
  colete, óculos); rival = "swept" com terno ameixa e detalhes dourados.
- "Ele freou sozinho e passou primeiro" (stories/freou-sozinho): animation-engine + Blender 5.2.6 LTS (cartoon-shorts-kit
  revogada pelo Bruno em 19/12/2026). Personagens: os bonecos fixos do E se? (regra abaixo), não o recorte 2D.

## CÂMERA DO E SE? (regra permanente, Bruno, 19/12/2026, a partir do vídeo seguinte ao "Pagou caro")
- Câmera MAIS ALTA: olho por volta de 2,2–3,5 m na escala do boneco (~3,3 m), mirando para baixo (vista de quem
  sobrevoa a cena), nunca mais na altura do joelho. Pés acima da faixa da legenda, nada atrás da legenda.
- VIAGEM ENTRE CENAS: o cenário é um mundo contínuo (cenas posicionadas no mesmo mapa) e a câmera viaja por ele de
  uma cena até a outra (sobrevoo, grua, travelling), mostrando o caminho. Alguns cortes secos são permitidos, mas a
  maioria das passagens é viagem contínua. Dentro da cena, a câmera também se desloca (travelling, órbita,
  aproximação); tomada parada só quando o beat pedir, e curta.
- Movimento suave (checks de câmera da engine PASS: sem tranco isolado; chaves extras além dos cortes); a câmera
  nunca atravessa geometria durante a viagem (`tools/check_contact.py` + `tools/check_clipping.py`).

## CÂMERA NUMÉRICA + RENDER POR CENA (regra permanente, Bruno, 23/12/2026)
Vale por cima da regra CÂMERA DO E SE? (altura, viagem) e por baixo da FÍSICA DE CONTATO (câmera nunca atravessa nada).
1. Nenhum beat descreve câmera só com adjetivo ("lento", "suave", "travado"). Todo beat traz números: escala
   inicial→final, deslocamento, duração e curva nomeada:
   - Pico, cubic-bezier(0.825, 0, 0.15, 1): mudar de enquadramento/escala.
   - Pico suave, cubic-bezier(0.695, 0, 0.29, 1): empurrão de câmera.
   - Freio longo, cubic-bezier(0.35, 0, 0, 1): entrada de objeto/personagem.
2. A câmera nunca para: deriva mínima em toda cena, escala 1,00 → 1,08–1,12 ao longo do beat.
3. Cada movimento começa 0,3–1,3 s antes de o anterior terminar; a velocidade nunca cai a zero entre beats/cenas.
4. O movimento CHEGA na palavra importante da narração: mantém a hora de chegada e adianta só o começo.
5. Push-in de impacto até ~1,45 na virada/contato. Pull-out de revelação começa em ~1,45 e abre para 1,00.
6. Alternar a direção do deslize entre beats vizinhos; nunca o mesmo movimento 3x seguidas.
7. Movimento linear proibido (exceto rolagem de fundo/textura).
8. A câmera continua sem atravessar geometria (`tools/check_contact.py` + `tools/check_clipping.py`).
Ferramentas: `tools/numcam.py` (curvas nomeadas, movimentos sobrepostos, escala = zoom pela lente) e
`tools/check_camspeed.py <história>` (lista a câmera de cada beat e faz o teste de velocidade).
Conferência obrigatória no relatório:
- Câmera de cada beat com os números usados (escala inicial→final, deslocamento, duração, curva).
- Teste de velocidade: velocidade mínima entre dois picos ÷ menor pico entre 10 % e 85 %. Abaixo de 10 % a câmera
  quase parou = reprova; corrige e re-renderiza o trecho antes de entregar.
Render por cena: cada beat/cena em arquivo separado e retomável (`tools/render_by_shot.sh <história> <qualidade>`;
se cair, continua da cena que faltou). `tools/render_by_shot.sh <história> <qualidade> --status` lista as cenas
prontas e as que faltam; o relatório diz isso. NÃO POSTAR sem ok do Bruno; nenhum render final sem aprovação.

## FRAMES BONS DE THUMBNAIL (regra permanente, Bruno, 26/12/2026) — critério de produção, igual contato e câmera
1. Frame-herói por beat: cada beat tem pelo menos 1 frame que, congelado, conta a cena sozinho (sujeito grande, ação
   legível, sem depender da legenda). Abertura (0–3 s) e virada/clímax são obrigatórios: candidatos oficiais de thumbnail.
   Nenhum frame do beat funciona congelado = beat mal enquadrado: ajustar câmera/pose antes do render final.
2. O frame-herói mostra o momento da aposta ou da consequência: personagem diante do objeto/escala da história (torre,
   tubarão, carro) com a diferença de tamanho ou o perigo visível num olhar. Expressão de tensão/surpresa do protagonista
   ou do rival legível em 120 px de largura (olho, boca, gesto); sem rosto de costas, cortado pela borda ou na sombra.
   Sem cartão A/B nem texto de escolha no frame; ficção só como HISTÓRIA DE FICÇÃO, fora do frame.
3. Enquadramento que lê em miniatura: sujeito com 40–60 % da altura do quadro; um elemento dominante por frame (dois
   competindo: um sai ou diminui); contraste forte sujeito × fundo, luz principal no sujeito; margem de segurança de 8 %
   em cada borda; nada de transição, borrão de movimento ou troca de cena: pico da ação, câmera no ponto mais próximo do push-in.
4. Entrega junto do render final: 3 candidatos 1080x1920 (PNG ou JPG) dos beats de abertura, virada e clímax, nomeados
   thumb-1, thumb-2, thumb-3; relatório com o timestamp exato e o beat de cada um; cada candidato conferido reduzido a
   120 px de largura (não entende = troca o frame ou ajusta o beat); sem legenda queimada sobre o sujeito (instante logo
   antes/depois da legenda, ou versão limpa do mesmo frame).
5. Não muda: contato/física, câmera numérica, elenco fixo, voz Luciano e narração de 55–65 s. Frame bom não justifica
   atravessar objeto, deslizar pé ou parar a câmera; frame-herói parado usa a deriva mínima (1,00→1,08–1,12), extraído no pico.

## CENÁRIO DO E SE? (regra permanente, Bruno, 19/12/2026)
- Caprichar nas texturas: mar, água, areia, sol, nuvem, montanha, todo o cenário. Relevo, pedras e vegetação
  modelados no Blender 5.2.6; céu, água e superfícies pintados no `look.glsl` com detalhe (sem cor chapada, sem
  ruído serrilhado). Referência: `stories/perdeu-a-perna` (domo do céu, `unfog`, mar e areia).

## PERSONAGENS FIXOS DO E SE? (regra permanente, Bruno, 19/12/2026)
- Todo vídeo do E se? usa SEMPRE os bonecos da animation-engine no estilo da vila do silêncio e da rodovia
  ("Ele pagou caro pra perder"): `pose()` de `engine.characters`, com os presets e o traço de tinta da engine.
- Vale mesmo que o brief peça "personagem 2D chapado", "recorte", cartoon-shorts-kit ou outro estilo: usar os bonecos
  e avisar o Bruno da troca. Personagem 2D chapado (`flat2d.py`) não entra mais.
- Elenco e descrição oficial: `docs/personagens-e-se.md` + ficha visual `docs/elenco-e-se.jpg`. Personagem novo = mesmo
  boneco com outro preset/cores, nunca outro estilo. Ajuste fino só no que já foi aprovado.
- Escala: boneco ~3,3 m na engine; veículos e móveis escalados para conversar com ele (caminhão 1,35x, carro 1,5x).

## BLENDER OFICIAL: 5.2.6 LTS
- Versão oficial do projeto: Blender 5.2.6 LTS (aprovada pelo Bruno em 19/12/2026). Não usar a 4.2 (fora de suporte desde jul/2026) nem a 5.3 (não é LTS).
- Nunca voltar para a 4.2 sem ok do Bruno. Se um script quebrar numa troca de versão, avisar antes de reescrever.
- Sessão nova: o contêiner não guarda o Blender. Reinstalar de blender.org e conferir o SHA-256 oficial:
  `https://download.blender.org/release/Blender5.2/blender-5.2.6-linux-x64.tar.xz` (checksum em `blender-5.2.6.sha256`),
  extrair em /opt e ligar `blender` em /usr/local/bin. Confirmar com `blender --version` → `Blender 5.2.6 LTS`.
- Modelos-herói (carroceria, placa de neve, carreta do canhão): `cd stories/e-se-silencio/blender && blender -b --factory-startup --python models.py`
  grava `../assets/*.npz`. Os .npz atuais foram gerados no 5.2.6.

## FÍSICA DE CONTATO (regra permanente, Bruno, 19/12/2026) — falhou um item, render reprovado
1. Nada atravessa nada (personagem × objeto × pessoa × parede × chão × teto). Proxies de colisão em personagem, objetos e
   cenário. Mão não entra no que segura; objeto não afunda na mesa nem flutua.
2. Caminhada: pé plantado a cada passo, sem deslize; passo casado com a velocidade; peso transferido; sobe e desce sutil.
   Andar sem mover as pernas, ou pernas movendo sem sair do lugar, reprova.
3. Chão e gravidade: tudo apoiado toca a superfície com sombra de contato macia. Nada flutuando/enterrado. Objeto largado
   cai e assenta com peso.
4. Mãos: contato exato ao pegar/empurrar/segurar/largar; objeto acompanha a mão sem escorregar nem girar sozinho.
5. Sentar/encostar/dirigir: apoio exato no assento/encosto/volante; corpo não atravessa banco nem painel; pés no chão ou
   no apoio. (O truque antigo do motorista "afundado abaixo do assoalho" está proibido.)
6. Veículos: rodas tocando o chão e girando na velocidade certa; nada atravessa carroceria, porta ou para-brisa.
7. Profundidade coerente (quem está atrás é coberto), escala consistente, sombra no chão na direção da luz.
8. Câmera nunca dentro de geometria nem atravessando nada; nenhum quadro escuro/lavado de transição quebrada.
9. Neve, poeira, água, fumaça, confete: partícula + rastro, nada sólido tipo isopor.
Entrega obrigatória: quadros de teste de contato (encostando, andando, segurando) antes dos trechos; teste de penetração
no filme inteiro com timestamps (`tools/check_contact.py`); checks da engine + teste de câmera/personagem dentro de
geometria. Contato que falhar e não tiver correção: parar e mostrar o quadro ao Bruno, nunca esconder.

## PERSONAGEM EM VEÍCULO (regra permanente, Bruno, 19/12/2026) — carro, avião, trator, barco, moto, trem
- Sentado certo no banco, proporcional ao veículo; cabeça abaixo do teto e visível pelo para-brisa/janela.
- Mãos no volante/manche/guidão, pés nos pedais/apoios, costas no encosto, cinto quando couber.
- Nada atravessa banco, painel, porta, vidro, carroceria ou teto.
- Interior modelado no Blender 5.2.6: banco, painel com detalhes, volante, pedais, retrovisor, vidro TRANSLÚCIDO
  (`scene.glass` + `tools/engine-patches/vidro-translucido.patch`). Interior vazio ou caixa colorida reprova.
- Exterior no mesmo padrão: para-brisa, faróis, rodas no chão girando sem patinar, para-choques, retrovisores.
- Entrar/sair: porta abre, corpo passa pela abertura, pé toca o chão antes do peso transferir.
- Quadro de teste obrigatório do personagem dentro do veículo (frente e lateral) antes dos trechos.
- Referência pronta: hatch de `stories/freou-sozinho` (`seated_driver()` + `blender/models.py hatch`).

## EXPRESSÕES, CÂMERA E COR (regra permanente, Bruno, 26/12/2026) — piloto Remotion/Three.js e próximos vídeos
- COR: cenário, textura e luz travados no padrão da RODADA 1 do piloto (`pilotos/remotion-jarro`, cor realista). A gradação
  laranja forte da rodada 2 não é o padrão. Personagem: pele quente, contorno grosso e borda dourada, sem lavar o cenário.
- EXPRESSÃO: rig facial paramétrico (números 0–1 ou graus, interpolados com easing; nada de trocar textura de rosto).
  Biblioteca única e versionada `expressoes.json` (10 presets base + todos os adicionais da especificação); nenhuma
  expressão solta no código de cada vídeo. Sem folha de aprovação prévia: o Bruno avalia no vídeo pronto.
- MAPA DE USO: gancho (0–3 s) com pico ligado à consequência (medo, choque, dor, fúria), nunca neutro; rival em deboche/
  superioridade/desprezo provocando e pego no flagra/humilhação/pânico na virada; medo em degraus; virada na palavra de
  impacto com push-in; clímax com a expressão mais forte segurada 600–900 ms; final nunca neutro; dois personagens nunca
  com a mesma expressão ao mesmo tempo; não leu a 120 px de rosto = exagerar 20 % olho/sobrancelha/boca; intensidade
  0,7–1,3 (acima de 1,0 só gancho e clímax; comum 0,8–1,0).
- TEMPO: troca em 120–200 ms (easeOutCubic, overshoot 10 % em olho e boca); pico 400–800 ms; relaxa em 300 ms; piscar a
  cada 2,4–4,0 s (fecha 70 ms, abre 110 ms, nunca no pico); pupila 80 ms antes da cabeça, cabeça gira em 250 ms easeInOut;
  idle: corpo 0,4 % da altura a cada 2,8 s e cabeça 1°; pico entra no quadro da palavra de impacto, nunca depois.
- CÂMERA POR BEAT: declarar altura_m, distancia_m, fov_graus (40–50), movimento (tipo + velocidade 0,15–0,35 m/s lateral ou
  0,10–0,25 m/s aproximação), personagem, expressão, intensidade, entrada na palavra e duração do pico; push-in de reação
  8–12 % da distância em 400 ms e segura; nenhum trecho de 1 s com a câmera quase parada.

## BIBLIOTECA DE ASSETS APROVADOS (regra permanente, Bruno, 27/12/2026)
- Fonte única: `assets/aprovados/` + `assets/aprovados/MANIFESTO.md` (quem, pose, pacote, vídeo). Só o traço simples aprovado:
  rosto branco, contorno preto grosso, tronco cápsula, membros palito. Pacote inicial 3D/esculpido, folhas de olhos/bocas e
  cenários fotorrealistas ficam fora: não catalogar, não usar.
- Vídeo novo puxa da biblioteca; nunca pedir de novo o que já existe. Pose que não existir: parar e pedir só aquela pose,
  nomeando o arquivo esperado. Nunca inventar desenho fora do traço aprovado.
- Asset novo recebido entra na biblioteca e no manifesto no mesmo commit do vídeo (`tools/aprovados/montar_biblioteca.py`,
  que só acrescenta). Nunca apagar nem sobrescrever asset aprovado sem ok do Bruno.

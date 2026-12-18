# CLAUDE.md — E se? (@Eselab.3D)

> 3ª versão, mesclada em 05/12/2026 a pedido do usuário (seções 12 e 13 novas; 1 e 8 atualizadas). Versões anteriores: `projeto_videos3d/CLAUDE_antigo_v2_ate_05-12-2026.md` e `projeto_videos3d/CLAUDE_antigo_ate_05-12-2026.md`.
> Atualizado em 11/12/2026: removido o formato A/B para os vídeos novos (V34 em diante, estilo Rick Clips igual ao V32).
> Atualizado em 12/12/2026: nova Seção 0 (formato Rick Clips, base na análise do RicksClips3000 de 11/12/2026). Ela substitui qualquer instrução contrária nas seções abaixo. Versão anterior: `projeto_videos3d/CLAUDE_antigo_v3_ate_12-12-2026.md`.
> Atualizado em 17/12/2026: nova Seção 15 (física de contato + qualidade visual), regra permanente dos dois canais.
> Atualizado em 17/12/2026: nova Seção 16 (detalhe extraído do Rick, vídeo do espinho), regra permanente do V36 em diante.
> Todo Short novo DEVE seguir este arquivo. Se uma regra conflitar com um pedido pontual, a regra deste arquivo vence.

## 0. Formato Rick Clips — regras de 12/12/2026 (vencem qualquer instrução contrária deste arquivo)

Vale para TODOS os próximos vídeos. Formato somente estilo Rick Clips, sem A/B (o V33 foi o último com A/B e fica como está).

1. **Gancho:** a primeira frase é uma ação absurda ou um paradoxo, já com a aposta, nos 3 primeiros segundos. Nunca abrir com data, nome ou contexto. “Você vê:” é a dobradiça: entra cedo para montar o tabuleiro, ou atrasado (~70% do vídeo) quando a explicação é o payoff.
2. **Motor da história:** protagonista desacreditado + plateia rindo em cena pelo menos 2 vezes + vingança da física/da história no final. Sem alguém sendo ridicularizado e depois provado certo, o roteiro não entra na fila. Explicador puro de ciência/curiosidade está proibido.
3. **Escalada em 3 tempos**, com repetição que piora. Explicação por analogia doméstica, ou nem nomeada. Um número exato por vídeo.
4. **Tema:** alternar vida real brasileira (trabalho, banco, trânsito, família — gera comentário) com mecanismo de objeto do dia a dia (gera view). Não copiar temas nem títulos do Rick.
5. **Título:** 5 a 7 palavras, SEM emoji, objeto concreto + consequência impossível. Manter a palavra-chave de busca quando houver volume, sem quebrar a fórmula.
6. **Duração:** 40 a 65 s conforme o mecanismo. Um mecanismo só = 40-48 s (~125-150 palavras); história com rival e escalada = 58-66 s (~180-230 palavras). Se passar, cortar texto com aprovação do Bruno, nunca acelerar a voz.
7. **Última frase = imagem/sentença final, nada depois:** sem moral, sem CTA, sem “comenta A ou B”, sem pedido de inscrição. O comentário fixado pede um relato do espectador sobre a história, nunca uma escolha.
8. **Movimento em camadas (item de QA):** composição nova a cada ~2 s sem corte duro, câmera sempre deslizando com leve inclinação, rosto mudando de expressão, personagem reagindo, ambiente vivo, nada parado por mais de 0,5 s. Caminhada de verdade, pés plantados sem deslizar. Legendas de 1-2 palavras em faixa segura, nunca sobre rosto/corpo. Música ~20 dB abaixo da voz, mudando de clima na virada; SFX sincronizado à ação.
9. **Selo:** ficção = `HISTÓRIA DE FICÇÃO`; fato real verificado = `HISTÓRIA DE FICÇÃO • FATOS REAIS`. Nunca “FATOS REAIS” em história inventada.
10. **Entrega:** 1080x1920 sem bordas, com ffprobe colado (width, height, duração, fps). Nenhum render final sem aprovação explícita do Bruno, com pente fino da prévia antes.

## 1. Quem somos

Canal **E se?** — @Eselab.3D — YouTube Shorts + Instagram Reels + TikTok + Facebook Reels. Mesmo vídeo nos 4 apps (ver Seção 12).
Formato: história de suspense — real e pouco conhecida, ou ficção claramente sinalizada como ficção — com reviravolta, contada em 3D no Blender com personagens flat 2D.
**Formato atual (11/12/2026, do V34 em diante): SOMENTE estilo Rick Clips, igual ao V32 do Pix.** História em 2ª pessoa ou fato real com reviravolta: gancho nos 3 primeiros segundos, escalada, virada (“Você vê:” / revelação) e a última frase é a maior revelação, sem moral depois.
- **Proibido nos vídeos novos:** cartão A/B, pergunta “comenta A ou B”, qualquer CTA de escolha no final.
- O comentário nasce da própria história e do comentário fixado, nunca de pergunta A/B dentro do vídeo.
- O V33 (Barry Marshall) foi o último com A/B e fica como está — não refazer.

Posicionamento único, em todo vídeo, banner, descrição e roteiro:
> Histórias de suspense em 3D. Com uma virada no final.

Não usar mais “Recorte Curioso” nem “aprenda como as coisas funcionam”. É suspense + reviravolta, não aula.

## 2. O formato que viraliza (referência: RicksClips3000)

O RicksClips fez 167M de views em 15 Shorts (5 acima de 10M) com este formato. Copiamos a mecânica, não o conteúdo:
- 40 a 65 segundos conforme o mecanismo (Seção 0, item 6), vertical 1080x1920, 30 fps.
- ~125 a 230 palavras narradas, ritmo rápido e natural.
- Um protagonista desacreditado, plateia rindo, uma reviravolta no final (Seção 0, item 2).
- Personagens flat 2D dentro de cenários 3D iluminados.
- Legendas de 1 a 2 palavras por vez, sincronizadas com a voz.
- Câmera sempre em movimento, poucos cortes duros.

Números do Rick para mirar: vídeo top 33M views. Nosso ritmo atual é ~1 mil views/vídeo. Para monetizar precisamos de 10M de views de Shorts em 90 dias. Volume sem acerto de formato não fecha a conta.

## 3. Roteiro — estrutura obrigatória em 7 beats

Escreva o roteiro COMPLETO antes de qualquer cena no Blender. Sem roteiro aprovado, não renderizar.

**Duração-alvo (Seção 0, item 6): um mecanismo só = 40-48s (~125-150 palavras); história com rival e escalada = 58-66s (~180-230 palavras). A duração manda, a contagem de palavras é referência. Os tempos dos beats abaixo são do formato longo; no curto, encolher na mesma proporção.**

1. **Hook — 0 a 3s, 9 a 14 palavras**
   Uma ação absurda ou um paradoxo, já com a aposta, com o motivo escondido. Sem data, sem nome, sem contexto.
   Ruim: “Embaixo de um reator que ainda está... tem uma piscina.”
   Bom: “Três homens entraram numa piscina radioativa. E você teria ido junto?”

2. **Setup — 3 a 12s**
   Quem, onde, UM número exato e o que está em jogo. A câmera viaja pelo cenário enquanto o narrador fala.
   Ex.: Chernobyl, maio de 1986, uma piscina embaixo do reator derretido. Se a água encontrar o material, vem uma segunda explosão.

3. **Você no lugar dele — 12 a 20s**
   Colocar o espectador dentro da história, em 2ª pessoa (“Você acorda.”, “Você abre o app.”), como no V32. Sem cartão A/B, sem pergunta de escolha na tela: a tensão vem do que está para acontecer.

4. **Escalada — 20 a 40s**
   3 tempos, com repetição que piora (a mesma ação, e a cada vez o risco e a plateia rindo crescem). Plateia rindo em cena pelo menos 2 vezes no vídeo.
   Ex.: água no joelho → escuro total → água radioativa → luz da lanterna some no cano.
   Nada parado por mais de 0,5 s: composição nova a cada ~2 s, sem corte duro (Seção 0, item 8).

5. **“Você vê,” / explicação — 40 a 48s (ou cedo, no setup)**
   “Você vê:” é a dobradiça: cedo para montar o tabuleiro, ou atrasado (~70%) quando a explicação é o payoff. Explicar o truque UMA vez, por analogia doméstica (soprar a sopa, bolo no forno) — ou nem nomear. 3 a 5 frases curtas.
   No Chernobyl: a válvula estava lá embaixo, no porão alagado. Abrir era esvaziar a piscina.

6. **Reviravolta — 48 a 55s**
   A maior revelação. Dar 7 a 10 segundos para ela respirar. Não apressar.
   No Chernobyl: “Dizem que os três morreram dias depois. MENTIRA.”
   Pausa. Depois: Baranov viveu até 2005. Ananenko dava entrevista em 2019.

7. **Payoff — 55 a 62s**
   Mostrar, não explicar. Última frase é a maior revelação, sem moral depois.
   Ex.: Ananenko: “Eu não sou herói.”
   Sem moral, sem CTA, sem pedido de inscrição. Fim na imagem/sentença final. Nada depois dela.

## 4. Regras duras de roteiro

- Linguagem de criança contando para um amigo. Frases curtas. Zero jargão.
- **No máximo 1 nome por vídeo.** No Chernobyl foram 3 (Ananenko, Bespalov, Baranov). Escolher 1 para falar, os outros só aparecem como “os três” ou em texto pequeno na tela.
- **Sem datas no hook.** Data só no setup, se for indispensável, e só uma vez.
- **Um número exato por vídeo** (ex.: 1986, 3 homens). Não empilhar números.
- **Checar os fatos antes de escrever.** Chernobyl: os três voluntários NÃO morreram dias depois — Baranov morreu em 2005, Ananenko deu entrevista em 2019. A reviravolta só funciona porque o fato é verdadeiro. Se não achar fonte confiável, trocar a história.
- Nunca inventar fala, número ou desfecho para “melhorar” a história.
- Selo no topo, uma vez só, pequeno: se for história real com fatos verificados → `HISTÓRIA DE FICÇÃO • FATOS REAIS`; se for ficção pura (como o V29) → só `HISTÓRIA DE FICÇÃO`. Nunca colocar “FATOS REAIS” em ficção.
- Não colocar legenda secundária no rodapé. Uma legenda por vez.

## 5. Visual — Blender

### Personagens (asset fixo, reutilizar sempre)
- Flat 2D: cabeça grande e redonda, olhos de ponto, corpo em feijão, pernas de palito, contorno grosso e escuro.
- Mesmo personagem em todos os episódios. Não redesenhar por vídeo. Criar rig/biblioteca: `assets/personagem_principal.blend`, variações de expressão (medo, coragem, surpresa) e de roupa por cor de episódio.
- Verde NÃO pode ser a cor principal da cena. No Chernobyl, o personagem de verde dominava um cenário escuro. Usar verde só no detalhe. Cor principal do episódio: definir por vídeo e manter.

### Cenários 3D
- Cenário 3D detalhado e iluminado, personagem 2D dentro dele. É o contraste que faz o formato funcionar.
- Luz: sol baixo e quente + sombras azul-roxo frias. **Sombras nunca pretas.**
- Regra de luz mínima: nenhuma cena pode ficar ilegível no celular com brilho em 50%. Se o porão é escuro, a lanterna é a luz principal + um fill azul fraco constante para nunca perder o personagem.
- Antes de renderizar, fazer um frame de teste de cada cena escura e olhar no celular.

### Câmera
- Câmera baixa, ampla, sempre deslizando. Poucos cortes duros.
- Corte a cada mudança de ideia, nunca por tédio. Composição nova a cada ~2 s, nada parado por mais de 0,5 s (Seção 0, item 8).
- Se o personagem anda, a câmera anda junto. Se ele para, a câmera faz push-in ou muda o ângulo.
- Erro do Chernobyl (15-23s): personagem parado no corredor escuro, câmera parada, 8 segundos sem novidade. Cortar para 2s por plano nesse trecho.

### Render
- 1080x1920, 30 fps, H.264/HEVC, áudio AAC.
- Duração final: 40-65s conforme o tipo (Seção 0, item 6). Se passar, cortar texto com aprovação do Bruno, nunca acelerar a voz.

## 6. Legendas

- 1 a 2 palavras por vez, branco em negrito com contorno preto, centralizadas no terço inferior.
- Sincronização palavra a palavra com a narração. Sem frase inteira na tela.
- **Revisão ortográfica obrigatória antes do render.** Erros que mataram a credibilidade do Chernobyl e NÃO podem se repetir:
  - `DENUCLEATOR` → escrever `DO REATOR`
  - `DEÇA` → `DESÇA`
  - `EM BAIXO` → `EMBAIXO`
  - `TRÊS CULPAS` → revisar a frase inteira
- Ler todas as legendas em voz alta antes de renderizar. Se uma legenda não faz sentido sozinha, reescrever.
- Sem texto pequeno duplicado no rodapé.

## 7. Voz / narração

- Uma voz só, narrador energético, rápido mas natural. Mesma voz em todos os vídeos.
- Pausas: 1s antes da reviravolta (“MENTIRA”), 0,5s antes da última frase.
- Não acelerar a voz para caber no tempo. Se não couber, cortar palavras.
- O áudio é gerado separado do vídeo e sincronizado por palavra — nunca embutir narração provisória no render final.

## 8. Pipeline no Claude Code (do zero, via código)

Para cada vídeo novo, seguir nesta ordem e não pular etapa:

1. `historia.md` — fato, fonte, reviravolta, por que é surpreendente.
2. `roteiro.md` — palavras e duração pelo tipo (Seção 0, item 6), com timestamps dos 7 beats.
3. `revisao.md` — checagem de fatos + revisão de português das legendas.
4. `storyboard_blender.md` — lista de cenas (máx. 12), com luz, câmera e ação por cena.
5. `publicacao.md` — título, descrições e hashtags para YouTube, Instagram, TikTok e Facebook (Seção 12).
6. `assets/` — reutilizar personagem e cenário; criar só o que for novo.
7. Render de teste em baixa resolução de 2 cenas (a mais escura e a do hook). Olhar no celular.
8. Render final + legendas + voz.
9. QA (seção 9). Se falhar em 1 item, corrigir e renderizar de novo. Não postar com “só esse errinho”.

Comando para começar um vídeo novo:
> Crie um Short sobre [tema] seguindo este CLAUDE.md. Primeiro entregue historia.md e roteiro.md com timestamps. Não gere nenhuma cena no Blender antes da minha aprovação do roteiro.

## 9. Checklist de QA — não postar se falhar em qualquer item

- [ ] Hook entende-se em 3s sem som, só com a legenda?
- [ ] Duração certa para o tipo (40-48s um mecanismo / 58-66s rival + escalada)? Duração é a regra dura.
- [ ] Protagonista desacreditado + plateia rindo em cena 2 vezes + provado certo no final?
- [ ] No máximo 1 nome falado e 1 data?
- [ ] Fatos checados com fonte? Reviravolta é verdadeira?
- [ ] Todas as legendas lidas em voz alta, sem erro de português?
- [ ] Nenhuma cena ilegível / preta no celular com brilho em 50%?
- [ ] Movimento em camadas: composição nova a cada ~2s sem corte duro, câmera deslizando com leve inclinação, expressões mudando, ambiente vivo, nada parado por mais de 0,5s?
- [ ] Caminhada de verdade, pés plantados sem deslizar?
- [ ] Teste automático de penetração (Seção 15): nada acima de 2 cm em nenhum quadro, relatório anexado à prévia?
- [ ] Quadro de comparação em qualidade cheia aprovado pelo Bruno (material, reflexo, luz) antes do render final?
- [ ] Legendas de 1-2 palavras na faixa segura, nunca sobre rosto/corpo?
- [ ] Música ~20 dB abaixo da voz, mudando de clima na virada; SFX sincronizado?
- [ ] Nenhum cartão A/B, nenhum “comenta A ou B”, nenhum CTA de escolha no vídeo?
- [ ] Reviravolta tem pausa e pelo menos 7s de respiro?
- [ ] Última frase é a imagem/sentença final, sem moral, sem CTA, sem pedido de inscrição e sem nada depois dela?
- [ ] Selo correto aparece só uma vez, no topo? Ficção pura = só “HISTÓRIA DE FICÇÃO”.
- [ ] Detalhe do Rick (Seção 16): reflexo da própria cena, material com variação, sombra consistente e de contato, 2-3 textos legíveis em português por cenário, figurantes sem repetição reagindo juntos, tempo e número como objeto físico, 1 dissolve + 1 travessia de vidro/parede + 1 voo descendo, interior funcional?

## 10. O que NÃO fazer (erros do vídeo Chernobyl)

1. Não começar com descrição técnica. Começar com o gancho.
2. Não deixar cena escura sem luz de preenchimento.
3. Não colocar 3 nomes + data + números no mesmo vídeo.
4. Não apressar o final. A reviravolta é o vídeo — dar tempo para ela.
5. Não duplicar legenda no rodapé.
6. Não mudar o conceito do canal por vídeo (suspense 3D + virada no final, sempre).
7. Não postar sem o teste de luz no celular.

## 11. Como medir se melhorou

Depois de cada post, anotar em `metricas.md`: views em 24h, retenção média, % que chegou ao final, número de comentários.
Meta de teste: 3 vídeos seguindo este arquivo. Se nenhum passar de 10 mil views em 7 dias, o problema é a escolha da história, não o render — trocar o tema, não a ferramenta.

## 12. Multi-plataforma — 1 vídeo, 4 apps

O vídeo é o MESMO MP4 1080x1920 para YouTube Shorts, Instagram Reels, TikTok e Facebook Reels. Não re-renderizar por app. O que muda é só texto.

| Item | YouTube | Instagram | TikTok | Facebook |
|---|---|---|---|---|
| Título | 5-7 palavras, sem emoji: objeto concreto + consequência impossível (palavra-chave de busca se tiver volume) | 1ª linha = hook | 1ª linha = hook | 1ª linha = pergunta |
| Descrição | 1-2 frases + 3-5 hashtags no fim | Legenda curta + 3-5 hashtags | Legenda 100-150 caracteres + 3-5 hashtags | 2-3 hashtags no máximo |
| Comentários | comentário fixado | comentário fixado | comentário fixado + responder 5 primeiros comentários | comentário fixado |
| Horário (Brasília, seg/qua/sex) | 13h | 18h | 20h | 20h |
| Capa | Frame da reviravolta | Frame da reviravolta | Frame do hook | Frame da reviravolta |

Para cada vídeo, gerar junto com o roteiro um arquivo `publicacao.md` com:
- Título YouTube (5-7 palavras, sem emoji, objeto concreto + consequência impossível)
- Descrição YouTube + hashtags
- Legenda Instagram + hashtags
- Legenda TikTok + hashtags
- Legenda Facebook + hashtags
- Tags YouTube (≤500 caracteres, só variações)
- Texto do comentário fixado: pede um relato do espectador ligado à história (ex.: “Já te chamaram de louco no trabalho e depois você estava certo? Conta aqui.”). Nunca pergunta de escolha nem A/B.

**Regras de postagem fixas (07/12/2026, valem para todos os vídeos):**
- Horários fixos (America/Sao_Paulo), seg/qua/sex: **13h YouTube · 18h Instagram · 20h TikTok + Facebook**. Pico da audiência é 18h-21h (ônibus viral saiu 18h15; Parte 2 às 18h11). Nenhum vídeo vai ao ar fora dessas janelas sem o Bruno pedir.
- Fuso: Metricool e conta Meta sempre em **America/Sao_Paulo**; agendar sempre com timezone America/Sao_Paulo.
- Arquivo que sobe para as 4 plataformas é sempre **1080x1920, sem bordas nem letterbox**. Se o render saiu em 720x1280, fazer upscale para 1080x1920 antes de postar (o Facebook limitou o Chernobyl por "qualidade do conteúdo" em 720x1280). Conferir com ffprobe o arquivo agendado.

Referência de publicação (horários, títulos, descrições, hashtags, capa e checklist pré-postagem): `projeto_videos3d/GUIA_CANAL_ESE.md`. Seguir o checklist da seção 8 do guia antes de agendar. Onde o guia ainda falar em “A ou B”, “Você decide” ou #VoceDecide, isso não vale mais (formato sem A/B desde o V34).

Nunca usar #viral / #fyp sozinhas. Nunca usar #Shorts no título. Hashtags fixas: #Ese #HistoriasDeSuspense #Suspense3D + 1-2 do tema (#VoceDecide saiu junto com o A/B).

## 13. Modo autônomo — gerar roteiro sozinho, nível Oscar, sem o Muse

> Se o Bruno não puder falar com o Muse, o Claude Code DEVE conseguir gerar um roteiro bom sozinho seguindo esta seção. Não pular nenhuma etapa.

### Princípios de roteiro digno de Oscar (em 60 segundos)
Um roteiro bom não é só informação — é emoção + virada. Todo roteiro precisa ter:
1. **Um personagem com um desejo claro.** O que ele quer? (Ex.: o carteiro quer provar que não é louco.)
2. **Um obstáculo que parece impossível.** (33 anos, sem dinheiro, todos rindo.)
3. **Uma tensão que cresce.** O espectador, em 2ª pessoa, sente o risco subir 3 vezes. Sem escolha A/B na tela.
4. **Uma reviravolta que reescreve tudo que veio antes.** O espectador tem que pensar “ah, então era isso”.
5. **Uma última imagem que fica na cabeça.** Não uma moral. Uma imagem. (O palácio pronto. O prata piscando de novo.)
6. **Verdade emocional, mesmo na ficção.** O espectador precisa sentir “e se fosse eu?”.

### Processo autônomo em 5 passos (obrigatório)

**Passo 1 — Escolher a história (não inventar)**
- Procure uma história real, pouco conhecida, com fonte confiável — ou ficção sinalizada. Critério obrigatório (Seção 0, item 2): alguém faz algo ridículo → riem dele em cena pelo menos 2 vezes → no final a física/a história prova que ele estava certo. Sem isso, não entra na fila.
- Se não achar fonte confiável em 5 minutos, DESCARTE a história e escolha outra. Nunca invente fato, fala ou número.
- Alternar os temas: vida real brasileira (trabalho, banco, trânsito, família — gera comentário) e mecanismo de objeto do dia a dia (gera view). Não copiar temas nem títulos do Rick.
- Temas que NÃO funcionam (proibidos): explicador puro de ciência/curiosidade, curiosidade sem personagem, lista de fatos, história sem ninguém ridicularizado e depois provado certo.

**Passo 2 — Gerar 10 hooks e escolher 1**
- Escreva 10 ganchos de 9-14 palavras: ação absurda ou paradoxo já com aposta. Cada um tem que se entender em 3s sem som.
- Elimine os que precisam de contexto, data ou nome para entender.
- Fique com o que cria a maior pergunta na cabeça: “como assim?”.
- Exemplo bom: “Ele tropeçou numa pedra. E decidiu construir um castelo.”
- Exemplo ruim: “Em 1879, um carteiro francês começou um projeto arquitetônico.”

**Passo 3 — Escrever o roteiro nos 7 beats (Seção 3)**
- Duração pelo tipo (Seção 0, item 6): 40-48s (~125-150 palavras) ou 58-66s (~180-230 palavras). 1 número exato, no máximo 1 nome falado. Escalada em 3 tempos com repetição que piora.
- Sem dilema A/B e sem CTA de escolha. Reviravolta com pausa de 1s. Final sem moral: a última frase é a maior revelação.

**Passo 4 — Auto-revisão (ler em voz alta, como se fosse o Muse)**
Faça estas perguntas e só avance se todas forem SIM:
- [ ] O hook se entende em 3s sem som?
- [ ] Eu me importo com o personagem nos primeiros 12s?
- [ ] A tensão sobe 3 vezes e o vídeo não tem nenhum A/B nem CTA de escolha?
- [ ] A reviravolta é verdadeira e muda tudo?
- [ ] A última frase é uma imagem, não uma lição?
- [ ] Li todas as legendas em voz alta sem erro de português?
- [ ] Tem protagonista desacreditado, plateia rindo 2 vezes e vingança da física/história no final?
- [ ] Contei as palavras e a duração estimada bate com o tipo (40-48s ou 58-66s)?
- Se qualquer resposta for NÃO, reescreva aquele beat. Não avance para o Blender.

**Passo 5 — Gerar `publicacao.md` junto**
- Junto com o roteiro, gere título, descrições e hashtags para YouTube, Instagram, TikTok e Facebook (Seção 12). Não deixe a publicação para depois.

### Comando autônomo
> Gere um Short sozinho seguindo este CLAUDE.md, sem ajuda externa. Escolha uma história real com fonte, gere 10 hooks e escolha 1, escreva o roteiro nos 7 beats (duração pela Seção 0, item 6), faça a auto-revisão da Seção 13 e só então gere historia.md, roteiro.md e publicacao.md. Não gere nenhuma cena no Blender antes de passar na auto-revisão.

## 14. Regras técnicas que continuam valendo (das versões anteriores)

Valem junto com as seções acima. Onde houver conflito, as seções 1 a 13 vencem, com as leituras abaixo.

- **Pipeline (18/12/2026, a pedido do Bruno):** usar o cartoon-shorts-kit por completo (`kit_shorts/`, fluxo do `SKILL.md`: personagem do kit, checadores, revisor separado, regras em `RULES.md`/`checks.ts`), com cenário e objetos modelados no Blender e carregados em GLB. O pipeline antigo fica arquivado (`projeto_videos3d/v2/calib_espinho/ARQUIVADO.md`). Onde este arquivo falar do pipeline antigo, vale o kit.
- **Motor (antigo, arquivado):** o "Blender" deste arquivo era o nosso pipeline: objetos modelados no Blender e cena montada em código (Remotion + three.js), personagem desenhado em 2D (`projeto_videos3d/v2/ESTILO.md`).
- **Câmera:** a câmera contínua de `ESTILO.md` §10/§11 (passagem de bastão entre personagens e objetos) é a forma de cumprir "poucos cortes duros" e "câmera sempre em movimento". "Corte a cada mudança de ideia" = nova passagem de bastão ou corte limpo; nunca plano parado por mais de 3 s.
- **Personagens:** `ESTILO.md` §15 (nunca o rosto de perfil do principal; rosto chapado e limpo, volume no corpo, sombra no chão, luz própria no personagem).
- **Visual realista:** `ESTILO.md` §14 (PBR/HDRI, texturas de foto); só o personagem é desenhado.
- **Pente fino:** `ESTILO.md` §13 (1 quadro a cada 10, em folhas) antes do render e antes da entrega, somado ao QA da seção 9.
- Não destruir o que já funciona. Manter versões recuperáveis e registrar mudanças em `projeto_videos3d/CHANGELOG.md` e no `LIMITACOES.md` do episódio.
- Voz: só ElevenLabs `eleven_v3` (`pt`, ou `en` no canal em inglês). Não gerar outra voz e não mudar a velocidade da narração.
- Não declarar render nativo 1080x1920 quando for ampliação. Não declarar sucesso sem verificar o arquivo produzido.
- **Idioma (11/12/2026):** toda mensagem para o Bruno é escrita somente em português — inclusive avisos curtos de andamento, legendas de arquivos enviados e qualquer texto. Nunca escrever para ele em inglês.
- **Entrega de arquivo final (11/12/2026, os dois canais):** exportação final sempre 1080x1920, sem bordas. Toda entrega vem com a saída do ffprobe do arquivo entregue (largura, altura, duração e fps) e o sha256. Nunca afirmar resolução sem medir o arquivo entregue. O envio pelo app pode reduzir o vídeo (o V32 chegou ao Bruno em 720x1280 a partir de um arquivo 1080x1920): mandar como anexo e também deixar cópia intacta em `projeto_videos3d/entregas/` no repositório.
- Não inventar fatos históricos ou científicos.
- Agendamento (Metricool): nunca marcar o selo de IA (YouTube isAiGeneratedContent, TikTok isAigc, Instagram isAiGenerated = false).
- Postagem: mandar em blocos (plataformas, títulos, descrições, hashtags, tags), e agora também o `publicacao.md` do episódio (seção 12). TikTok e Instagram: no máximo 5 hashtags; Facebook: 2-3.
- Capa = quadro do próprio vídeo. Identidade: 3D toon, Poppins, amarelo. Selo conforme a seção 4 (ficção pura = só `HISTÓRIA DE FICÇÃO`).

## 15. Física de contato + qualidade visual — REGRA PERMANENTE (17/12/2026, vale para E se? e Raio-X)

Texto completo em `projeto_videos3d/REGRA_FISICA_CONTATO_E_QUALIDADE.md` (vale igual a esta seção). Vídeo que atravessa objeto, pessoa ou parede não passa no pente fino e não renderiza.

**Física de contato (ninguém atravessa nada):**
1. Proxies de colisão em tudo: cápsula no corpo inteiro do personagem + esferas nas mãos e nos pés; caixa/cápsula em parede, porta, mesa, cadeira, tronco, pedra, veículo; outros personagens = sólidos.
2. A cada quadro, testa cápsula contra caixas; se penetrou, empurra para fora pelo caminho mais curto até só encostar (folga 1-2 cm). Nunca atravessa, nem por um quadro. Deslizar na parede pode; entrar, nunca.
3. Pés plantados: raio para baixo, planta na altura real do chão/objeto; pé no chão não desliza (travado enquanto o corpo passa por cima); em degrau, pedra ou galho, apoia na superfície real com o tornozelo acompanhando.
4. Mãos travadas no ponto de contato (sem atravessar, sem flutuar); objeto segurado acompanha a mão com peso (leve atraso e balanço). Sentado: quadril na altura do banco, costas encostadas, pés no chão.
5. Teste automático de penetração obrigatório antes da prévia: varre quadro a quadro; penetração > 2 cm em qualquer quadro reprova. Entregar com a prévia o relatório: maior penetração e em que segundo.

**Qualidade visual (nível Rick):**
1. PBR em toda superfície (cor, rugosidade, normal map; madeira com veio, pedra com grão, tecido com trama, metal com reflexo), texturas livres de alta resolução (Poly Haven) em escala realista, sem esticar nem repetição visível. Personagem continua flat 2D; o cenário 3D em volta é realista e rico.
2. HDRI da própria cena iluminando e refletindo; luz principal suave com sombra macia e definida; fill para a sombra nunca ficar preta (azul-roxa ou quente); luz de contorno separando o personagem do fundo; cena noturna legível com brilho 50% (fill constante, nunca breu).
3. Acabamento: render com denoise, sem ruído no quadro parado; final 1080x1920, 30 fps, com ffprobe colado na entrega; antes do render final, um quadro de comparação em qualidade cheia para o Bruno aprovar material, reflexo e luz.

**O que não muda:** nenhum render final sem aprovação do Bruno e pente fino quadro a quadro.

Item de QA (seção 9): “Teste de penetração ≤ 2 cm em todos os quadros, com relatório anexado à prévia?”

## 16. Detalhe extraído do Rick (vídeo do espinho): REGRA PERMANENTE (17/12/2026, do V36 em diante)

Texto completo e itens de QA em `projeto_videos3d/REGRA_DETALHE_RICK.md` (vale igual a esta seção). Referência: "The Spike Effect", folhas em `projeto_videos3d/analysis/rick_espinho/`.

1. **Reflexo e material:** toda superfície lisa (lataria, vidro, metal, água, piso molhado) reflete o mapa de ambiente da própria cena, nunca um reflexo genérico. Material com variação (pintura com brilho e poeira, tijolo com textura, asfalto com marca de pneu e remendo); nenhum objeto grande com cor chapada. Sombra longa e macia do sol, na mesma direção na cena inteira; personagem sempre com sombra de contato.
2. **Texto no cenário:** 2-3 textos legíveis por cenário que contam piada ou contexto (placa, outdoor, nome na porta, caixa com quantidade, cartaz, placa de carro, tela de celular). Sempre em português e coerente com a história. Quem pausar tem que ser premiado.
3. **Figurante e multidão:** nenhum figurante repetido (roupa, cabelo, cor, expressão). A multidão reage junto à frase (ri, aponta, comemora, protesta). Perto da câmera, expressão própria; longe, silhueta simples.
4. **Tempo passando:** mostrado no cenário (placar, estação, luz, objeto envelhecendo, ninho aparecendo). O número importante da história vira objeto físico (placar, relógio, calendário, contador) e muda na frente do espectador.
5. **Transição e câmera:** dissolve com o personagem parado e o cenário trocando em volta. Pelo menos uma vez por vídeo, a câmera atravessa vidro ou parede para o interior sem corte. Voo descendo de cima da cidade até o personagem para abrir ou fechar ato.
6. **Interior e objeto:** detalhe funcional (painel aceso, relógio, costura do banco, objeto pessoal no suporte). Objeto usado tem peso, balanço e som. Cinto, alça, corda e tecido acompanham o corpo e deformam com ele, nunca atravessam (teste de penetração da Seção 15).

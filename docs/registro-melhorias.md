# Registro de melhorias do E se? (pedidos do Bruno)

**Travado:** estas regras só mudam com o ok do Bruno. Claude não altera, não remove e não flexibiliza nenhum item
sem pedir antes. Item novo entra aqui com data e origem. O CLAUDE.md traz a versão operacional de cada regra.

| Data | Melhoria pedida | Onde vale | Regra no CLAUDE.md |
|---|---|---|---|
| 19/12/2026 | Personagens sempre os bonecos da engine, no estilo da vila do silêncio e da rodovia ("Pagou caro"), mesmo que o brief peça 2D chapado ou recorte | todos os vídeos | PERSONAGENS FIXOS |
| 19/12/2026 | animation-engine + Blender 5.2.6 LTS como ferramentas oficiais; cartoon-shorts-kit fora; nunca voltar à 4.2 | todos | FERRAMENTAS / BLENDER |
| 19/12/2026 | Física de contato: nada atravessa nada, pé plantado sem deslize, nada flutuando nem enterrado, mãos com contato exato, sentar e dirigir com apoio exato, rodas no chão, câmera fora de geometria, partículas com rastro. Teste de penetração no filme inteiro antes de entregar | todos | FÍSICA DE CONTATO |
| 19/12/2026 | Personagem em veículo sentado de verdade (mãos, pés, costas, cinto), interior modelado no Blender com vidro translúcido, quadros de teste de frente e de lado | todo veículo | PERSONAGEM EM VEÍCULO |
| 19/12/2026 | Reaplicar o patch do vidro translúcido em sessão nova | toda sessão | topo do CLAUDE.md |
| 19/12/2026 | Caprichar nas texturas, desenhando no Blender se necessário: mar, água, areia, sol, nuvem, montanha, todo o cenário | todos (começou em "Perdeu a perna") | CENÁRIO |
| 19/12/2026 | Mais viagem de câmera | a partir do vídeo seguinte ao "Pagou caro" | CÂMERA |
| 19/12/2026 | Câmera mais alta (olho em 2,2–3,5 m na escala do boneco, mirando para baixo) | idem | CÂMERA |
| 19/12/2026 | Câmera viajando pelo cenário de uma cena até a outra (mundo contínuo); alguns cortes permitidos, a maioria das passagens em viagem contínua | idem | CÂMERA |
| 19/12/2026 | Voz fixa Luciano (FOhTvAmqIK234DPck9zT), velocidade normal, voz só depois do texto aprovado | todos | VOZ FIXA |
| 19/12/2026 | Render em etapas (rascunho → prévia com ok → final com ok); NÃO POSTAR sem ok | todos | Regras de produção |
| 19/12/2026 | "Perdeu a perna": rótulo FATOS REAIS; perna direita curta do Rafael sem ferimento, sangue ou prótese; espuma cobre todo o ataque, nenhum contato do tubarão com o corpo | "Perdeu a perna" | `stories/perdeu-a-perna/story.md` |
| 23/12/2026 | Câmera numérica: todo beat com escala inicial→final, deslocamento, duração e curva nomeada (Pico, Pico suave, Freio longo); câmera nunca para (deriva 1,00→1,08–1,12); movimentos sobrepostos 0,3–1,3 s; chegada na palavra; push-in de impacto até ~1,45 e pull-out de 1,45 a 1,00; alternar direção; nada linear. Relatório com os números por beat e teste de velocidade (mínimo entre picos ÷ menor pico entre 10 % e 85 %) | todos (começou na "Torre de mil metros") | CÂMERA NUMÉRICA |
| 23/12/2026 | Render por cena em arquivos separados e retomáveis; relatório diz quais cenas estão prontas e quais faltam | todos | CÂMERA NUMÉRICA + RENDER POR CENA |
| 25/12/2026 | Exceção de voz só em "A torre de mil metros perdeu": Bruno gerou a narração à mão no ElevenLabs com "Luciano - Calm, Friendly, Natural" (modelo Eleven v4) e aprovou usar essa voz ("Pode utilizar a voz que usei"). A regra da VOZ FIXA continua valendo para os outros vídeos. | torre-mil | VOZ FIXA DO E SE? (exceção aprovada) |
| 26/12/2026 | Frames bons de thumbnail: frame-herói por beat (abertura e virada/clímax obrigatórios); aposta ou consequência com escala/perigo visível e expressão legível em 120 px; sujeito com 40–60 % da altura, um elemento dominante, contraste forte, margem de 8 %, sem transição/borrão; entrega de thumb-1/2/3 em 1080x1920 com timestamp e beat, conferidos a 120 px, sem legenda sobre o sujeito; nada disso justifica quebrar contato ou parar a câmera | todos (a partir do próximo vídeo) | FRAMES BONS DE THUMBNAIL |
| 26/12/2026 | Exceção de duração só em "O jarro vazio derrubou o rival": narração do brief com 128 palavras (alvo 45 s), aprovada pelo Bruno fora da faixa de 55–65 s; câmera segue a regra alta de 19/12 (não a "baixa e larga" do brief) | jarro-vazio | FRAMES BONS DE THUMBNAIL item 5 (exceção aprovada) |
| 27/12/2026 | Exceção de personagem e ferramenta só em "Ele trocou a placa do carro": usa o animated-shorts-kit (Three.js + Remotion, luz Full, personagens do kit) no lugar dos bonecos da animation-engine e do Blender. As regras gerais continuam valendo fora dele. Condições: roteiro de 156 a 185 palavras com Luciano; roteiro e plano aprovados antes de construir; prévia 540x960 primeiro; 20 frames do Rick x 20 nossos medidos, corrigindo só a maior diferença da v1 à v6; item grave nos checks não renderiza; final 1080x1920 só com aprovação explícita | placa-trocada | PERSONAGENS FIXOS, FERRAMENTAS OFICIAIS e BLENDER OFICIAL (exceção aprovada) |
| 28/12/2026 | Mesma exceção de personagem e ferramenta (animated-shorts-kit, Three.js + Remotion) só em "Ele vendeu a mesma casa por 12 anos". Pedida junto com o roteiro e respondida com "Pode ser". As regras gerais continuam valendo fora dele | casa-doze-anos | PERSONAGENS FIXOS, FERRAMENTAS OFICIAIS e BLENDER OFICIAL (exceção aprovada) |
| 28/12/2026 | Mesma exceção de personagem e ferramenta (animated-shorts-kit, Three.js + Remotion) só em "Ele pagou todas as contas e não gastou um centavo". Aprovada pelo Bruno junto com o roteiro ("Aprovado"). As regras gerais continuam valendo fora dele | cheque-do-gato | PERSONAGENS FIXOS, FERRAMENTAS OFICIAIS e BLENDER OFICIAL (exceção aprovada) |
| 31/12/2026 | Mesma exceção de personagem e ferramenta (animated-shorts-kit, Three.js + Remotion) só em "Ele cobrou estacionamento por 20 anos numa rua que não era dele". Aprovada pelo Bruno junto com o roteiro ("Aprovado"). As regras gerais continuam valendo fora dele | estacionamento-vinte-anos | PERSONAGENS FIXOS, FERRAMENTAS OFICIAIS e BLENDER OFICIAL (exceção aprovada) |
| 01/01/2027 | Mesma exceção de personagem e ferramenta (animated-shorts-kit, Three.js + Remotion) só em "Ele trabalhou 15 anos numa empresa que nunca contratou ele". Aprovada pelo Bruno junto com o roteiro ("Aprovado."). As regras gerais continuam valendo fora dele | quinze-anos | PERSONAGENS FIXOS, FERRAMENTAS OFICIAIS e BLENDER OFICIAL (exceção aprovada) |

## Estacionamento por vinte anos — correções da v2 (pedido do Bruno, 31/12/2026)
- Texto de placa, letreiro e recibo tem que ler certo de qualquer ângulo. Teste automático no filme todo: `estudio/src/engine/check/espelhado.ts` (geometria) + `espelhado.py` (imagem do vídeo pronto; com `--inverter` ele tem de reprovar tudo).
- Passagem entre cenários vizinhos: a câmera se afasta da fachada no meio do caminho (`rec` em `numcam.ts`), nunca rente à parede.
- Recibo ou papel citado na narração: inteiro no quadro e legível.
- Figurante de fundo com rosto legível, nunca rosto vazio.
- Legenda a 80 % da altura neste vídeo, fora do corpo quando der e nunca sobre rosto.

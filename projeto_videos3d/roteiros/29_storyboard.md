# V29 — Storyboard detalhado: "Seu motorista chegou"
# Canal E se? (@Eselab.3D) — ficção

> Fonte: roteiro aprovado, 188 palavras, narração final ElevenLabs de 62,1 s, sem aceleração.
> Arquivo de referência: `projeto_videos3d/roteiros/29_corrida_v2.md`
> Regras: `CLAUDE.md` do projeto. Selo: só `HISTÓRIA DE FICÇÃO`, uma vez, pequeno, no topo.
> Não renderizar o vídeo final antes de aprovar este storyboard + o teste de luz das cenas 5, 6 e 7.

## 0. Mapa de tempos (narração medida)

| Beat | Tempo | Palavras (aprox.) | Marco de áudio |
|---|---|---|---|
| Hook | 0–3 s | 12 | — |
| Contexto | 3–12 s | ~30 | — |
| Dilema A/B | 12–20 s | ~19 | Pausa 12,0 s (0,69 s) antes de "E agora?" |
| Escalada | 20–36 s | ~58 | — |
| Você vê | 36–43 s | ~22 | — |
| Reviravolta | 43–55 s | ~27 | Pausa 43,0 s (1,19 s) antes da reviravolta |
| Final + CTA | 55–62,1 s | ~20 | Pausa 54,3 s (0,66 s) antes de "Do outro lado da rua" |
| **Total** | **0–62,1 s** | **188** | Fala sozinha: 60,1 s; pausas: ~2 s |

Regra de ouro deste vídeo: **é tudo de noite (2h da manhã).** Se a luz falhar, o vídeo inteiro vira o erro do Chernobyl (cenas 15–23 s ilegíveis). Ver seção 3 antes de renderizar.

### Assets fixos (reutilizar, não redesenhar)
- **Protagonista ("você"):** mesmo asset flat 2D de sempre — cabeça grande redonda, olhos de ponto, corpo em feijão, pernas de palito, contorno grosso escuro. Roupa deste episódio: camisa escura + calça escura (verde SÓ num detalhe pequeno, nunca cor principal). Expressões: neutro → tenso → medo → alívio.
- **Motorista:** mesmo asset, silhueta escura, rosto sempre em sombra parcial com rim light azul. Nunca mostrar o rosto dele com clareza — o mistério é o ponto.
- **Carro prata:** UM único modelo 3D prata, reutilizado em todas as cenas. Faróis com formato próprio (retangular, luz branca-azulada). Placa nunca legível. Estado dos faróis por cena está no checklist de continuidade — é o principal erro a evitar.
- **Carro do app (carro atual):** modelo 3D escuro, diferente do prata, interior iluminado por luz de teto fraca + brilho do celular.
- **Cenários:** rua de festa (cena 2), interior do carro (cenas 3, 5, 6, 7, 8), rua residencial (cenas 5, 6, 7), posto de gasolina (cenas 9, 10), calçada (cenas 11, 12). Todos 3D, detalhados, iluminados — personagem 2D dentro deles.

### Luz-mestre da noite (vale para todas as cenas)
- **Fill base constante:** luz azul-roxa fraca em toda a cena, em todas as cenas noturnas. Sombras nunca pretas. Teste: frame parado no celular com brilho em 50% — o personagem tem que ser legível.
- **Luz quente de contraste:** amarelo da festa (cena 2), luz do teto do carro (cenas 3, 5–8), luz branca forte do posto (cenas 9–10). Quente x frio é o que dá o look do formato.
- **Luzes práticas (sempre acesas como fonte visível):** farol do prata, lanternas, tela do celular, letreiro do posto. Toda fonte de luz aparece na tela — nada de luz "do nada".
- **Regra de teste:** antes do render final, 1 frame de teste de cada cena escura (5, 6, 7) olhado no celular. Se o personagem sumir, subir o fill azul antes de renderizar de novo.

---

## 1. Cenas (12 no total — não criar cena 13)

### Cena 1 — 0–3 s — Hook
- **Narração:** "Seu motorista chegou. Só que você já está dentro de outro carro."
- **Tela (Blender):** interior do carro à noite, plano fechado no protagonista no banco de trás, olhando para a janela. Ao fundo, desfocado, a silhueta do motorista no volante. Selo `HISTÓRIA DE FICÇÃO` pequeno no topo. Legenda 1–2 palavras por vez, branco bold com contorno preto, terço inferior.
- **Ação do personagem:** protagonista parado, olhos arregalados, vira a cabeça devagar para a janela na palavra "outro". Motorista imóvel, só os olhos no retrovisor.
- **Câmera:** baixa, plano fechado, push-in lento e contínuo em direção ao rosto do protagonista. Sem corte. Câmera nunca parada.
- **Luz:** fill azul-roxo + luz fraca do painel do carro no rosto. Rosto sempre legível.
- **SFX:** nenhum nos primeiros 2 s (deixar o hook respirar). Em 2,5 s, um *click* baixo de porta travando — antecipa a cena 5.

### Cena 2 — 3–7 s — Contexto: a festa, 2h da manhã
- **Narração:** "Duas da manhã, na porta de uma festa. Pela janela de trás, um carro prata pisca o farol."
- **Tela:** exterior noturno, porta de uma festa com luz amarela quente saindo pela porta, algumas pessoas flat 2D ao fundo (desfocadas, sem falar). Em primeiro plano, o carro escuro parado; pela janela de trás vê-se o protagonista. Ao fundo, na rua, o carro prata parado, farol piscando 2 vezes.
- **Ação:** protagonista entra no carro e fecha a porta (2 s). Pessoas da festa acenam e se afastam. O farol do prata pisca — é o único movimento ao fundo.
- **Câmera:** travelling lateral baixo, da porta da festa até o carro, depois sobe levemente para a janela de trás. Movimento contínuo, sem corte.
- **Luz:** amarelo quente da festa x azul da noite. O carro prata é recortado pelo próprio farol — nunca uma mancha cinza no escuro.
- **SFX:** música de festa abafada ao fundo (baixa, 2 s, some quando a porta fecha) + *pisca-pisca* do farol (som suave, sincronizado com o flash).

### Cena 3 — 7–12 s — Contexto: o motorista errado
- **Narração:** "Aquele era o seu. O homem no volante não perguntou seu nome."
- **Tela:** interior do carro, plano médio: protagonista no banco de trás, motorista de costas no banco da frente, espelho retrovisor no centro do quadro. O celular do protagonista na mão, tela acesa com o app.
- **Ação:** protagonista olha para o motorista, esperando a pergunta que não vem. Motorista não vira a cabeça, mãos firmes no volante. O carro começa a andar devagar.
- **Câmera:** plano médio por cima do ombro do motorista, deslizando devagar para o retrovisor, onde os olhos dele aparecem. Push-in de 5 s, sem corte.
- **Luz:** luz de teto fraca + brilho azul da tela do celular no rosto do protagonista. Rosto do motorista em sombra, só os olhos com rim light azul.
- **SFX:** motor ligando (baixo) + rua passando (ruído de pneus suave). Nada por cima da narração.

### Cena 4 — 12–20 s — Dilema: cartão A/B
- **Narração:** "E agora? A: você fica quieto e manda mensagem pro motorista do app. B: você pede pra descer. Agora."
- **Tela:** CARTÃO A/B em tela cheia, sobre o interior do carro desfocado ao fundo. **A** em cima, **B** embaixo, letras enormes, legíveis no celular. Abaixo de cada letra, a ação em texto pequeno: "A — fica quieto e manda mensagem" / "B — pede pra descer". A pausa de 0,69 s aos 12,0 s é o respiro antes de "E agora?".
- **Ação:** protagonista olha para a câmera (quebra da 4ª parede, 1 s), depois olha para o celular. Nenhum outro movimento — o cartão é o foco.
- **Câmera:** parada sobre o cartão por 2 s, depois push-in bem lento no "A" e no "B" alternando. O cartão fica na tela por todo o beat (8 s). Pausa de 1 s com o cartão parado no fim, para o espectador pensar.
- **Luz:** cartão com fundo escuro azulado, letras brancas/amarelas com contorno — contraste máximo. Fundo desfocado, mas ainda legível.
- **SFX:** silêncio total na pausa de 0,69 s. Depois, um *tick* de relógio suave em "Agora." (1x, baixo).

### Cena 5 — 20–25 s — Escalada 1: a mensagem e a casa
- **Narração:** "Você manda a mensagem. Ele passa direto pela sua casa."
- **Tela:** plano dividido em 2 tempos sem corte duro: (1) close no celular — dedo digitando, mensagem "sou eu, tô no carro errado?" sendo enviada; (2) janela do carro — a casa do protagonista passando, sem parar, rua residencial à noite.
- **Ação:** protagonista digita rápido, olha para fora, vê a própria casa passando e o rosto muda para tensão. Motorista não reage.
- **Câmera:** (1) close no celular com leve tilt para cima; (2) travelling pela janela acompanhando as casas — a câmera anda com o carro, nunca parada. Transição por deslize, não por corte seco.
- **Luz:** brilho do celular no rosto + postes de rua passando (luzes amarelas que cruzam o quadro e mantêm o interior legível). **Teste de luz obrigatório nesta cena.**
- **SFX:** *teclado do celular* (3 toques) + *whoosh* de envio da mensagem + som de rua passando.

### Cena 6 — 25–30 s — Escalada 2: as travas e o prata colado
- **Narração:** "As travas descem. O celular vibra: é o motorista do app. Tô logo atrás de vocês. Você vira. O prata tá colado no vidro, de farol apagado."
- **Tela:** interior do carro: close nas travas descendo (travas das 4 portas, sincronizado). Corte para o celular vibrando na mão, tela acesa: "Tô logo atrás de vocês." Protagonista vira a cabeça para trás. Pela janela traseira: o MESMO carro prata, bem perto, faróis APAGADOS, só a silhueta recortada pela luz da rua.
- **Ação:** travas descem juntas (protagonista tenta uma, não abre). Celular vibra na mão dele. Ele vira o corpo para olhar para trás, olhos arregalados.
- **Câmera:** close nas travas → tilt rápido para o celular → giro de 180° acompanhando o olhar dele para a janela traseira. Câmera sempre em movimento; nenhum plano parado mais de 2 s.
- **Luz:** o prata sem farol é o maior risco de cena escura deste vídeo. Solução: rim light azul forte na lateral do prata + luz de um poste atrás dele, para a silhueta ficar recortada. Fill azul no interior do carro nunca abaixo do mínimo. **Teste de luz obrigatório.**
- **SFX:** *clack-clack* das travas descendo (sincronizado, 0,5 s) + *vibração do celular* (buzz curto) + som grave de suspense (1 nota, baixa, por baixo).

### Cena 7 — 30–36 s — Escalada 3: o retrovisor e a aceleração
- **Narração:** "No retrovisor, o homem te olha e diz: 'Não olha pra trás.' Ele acelera. O prata também."
- **Tela:** close no retrovisor: os olhos do motorista, que encaram a câmera. Depois, plano do velocímetro subindo / rua passando mais rápido pela janela. Ao fundo, o prata acompanha, mantendo a distância.
- **Ação:** motorista fala sem virar a cabeça — só os olhos no espelho. Protagonista engole em seco, segura o banco. O carro acelera (o cenário passa mais rápido).
- **Câmera:** push-in lento no retrovisor (3 s) → travelling rápido pela janela lateral, acompanhando a velocidade. A aceleração é mostrada pela velocidade do cenário, não por tremida de câmera.
- **Luz:** luz do painel no rosto do motorista (sombra + rim azul). Rua com postes passando mais rápido — manter o interior legível.
- **SFX:** voz do motorista? NÃO — a fala é narrada pelo narrador, não dublar o motorista. Efeitos: *motor acelerando* (subida suave) + pneus na rua. A frase "Não olha pra trás" cai no silêncio de motor (sem música).

### Cena 8 — 36–43 s — Você vê: a explicação
- **Narração:** "Você vê: quem aceitou sua corrida sabe seu nome, a festa e a sua rua. E você acabou de contar onde está."
- **Tela:** visual de explicação, sem ação de perseguição: tela do celular em close, mostrando o app — nome, ponto de partida (festa) e destino (rua/casa) em cartões que aparecem um por um. Ao fundo, desfocado, o protagonista olhando para o celular com expressão de "entendi".
- **Ação:** os 3 cartões aparecem em sequência (nome → festa → rua), cada um com um *pop* visual leve. Protagonista abaixa o celular devagar.
- **Câmera:** push-in lento no celular, depois tilt para o rosto do protagonista. Movimento contínuo.
- **Luz:** brilho do celular como luz principal nesta cena + fill azul. É a cena mais clara da escalada — o "entendimento" precisa de luz.
- **SFX:** 3 *pops* suaves (um por cartão) + silêncio por baixo. Nenhum som de perseguição aqui — é o respiro antes da reviravolta.

### Cena 9 — 43–48 s — Reviravolta 1: o posto
- **Narração:** "Ele entra num posto cheio de luz, com uma viatura."
- **Tela:** exterior: o carro escuro entra num posto de gasolina MUITO iluminado (luz branca forte, letreiro aceso). Uma viatura parada ao lado, com o contorno visível. O prata, ao fundo, passa reto. A pausa de 1,19 s aos 43,0 s é o respiro antes da reviravolta — deixar 1 s de silêncio visual (carro entrando no posto, sem narração).
- **Ação:** carro vira para o posto e para. Protagonista olha para a viatura, alívio visível. Motorista mantém as mãos no volante, sem reagir.
- **Câmera:** travelling largo, de fora, acompanhando o carro até o posto; depois plano aberto do posto inteiro, com o carro, a viatura e o prata ao fundo. É o plano mais claro e mais aberto do vídeo — o contraste com a noite escura é a reviravolta visual.
- **Luz:** luz branca forte do posto como luz principal (a mais forte do vídeo). Fill azul mantido nas bordas. Esta cena deve ser a mais legível do vídeo.
- **SFX:** som de posto (ambiente aberto) + freio suave do carro parando. Silêncio de 1 s na pausa — sem música.

### Cena 10 — 48–55 s — Reviravolta 2: o prata some, a porta destrava
- **Narração:** "O prata passa reto e some. A porta destrava. Desce."
- **Tela:** (1) o prata passa reto pela entrada do posto, sem parar, e some na noite; (2) close na trava da porta subindo (destravando); (3) protagonista abrindo a porta e descendo, pé na calçada do posto.
- **Ação:** prata some ao fundo (2 s). Trava sobe com *click*. Protagonista desce devagar, olhando para trás uma vez.
- **Câmera:** plano do prata sumindo (travelling que acompanha até ele desaparecer) → tilt para a trava → plano baixo do pé descendo para a calçada. 3 tempos, transições por deslize.
- **Luz:** luz do posto ainda forte; o prata some na parte escura da rua, mas a silhueta dele tem que ser visível até o último frame (rim light). Não deixar ele virar mancha preta.
- **SFX:** carro passando (whoosh, diminuindo) + *click* da trava destravando (nítido, é o som da libertação) + passos na calçada.

### Cena 11 — 55–59 s — Final: respira e o celular vibra de novo
- **Narração:** "Respira. E o celular vibra de novo: seu motorista chegou."
- **Tela:** protagonista na calçada do posto, plano médio, respirando fundo, ombros relaxando. Close no celular vibrando na mão dele: "Seu motorista chegou."
- **Ação:** protagonista fecha os olhos e respira (2 s). Celular vibra — ele olha para a tela, confuso/aliviado. Nenhuma pressa aqui.
- **Câmera:** push-in bem lento no rosto dele, depois tilt para o celular. Movimento contínuo e calmo — é o respiro do vídeo.
- **Luz:** luz branca do posto + fill azul. Rosto totalmente legível.
- **SFX:** respiração audível (1x, suave) + *vibração do celular* (buzz) + *ping* de notificação do app.

### Cena 12 — 59–62,1 s — Final: o loop e o CTA
- **Narração:** "Do outro lado da rua, um carro prata pisca o farol. E você, teria ficado ou descido? Comenta A ou B."
- **Tela:** plano aberto da rua, do outro lado: o MESMO carro prata parado, faróis piscando 2 vezes (igual à cena 2 — é o loop). Depois, cartão final: "E você, teria ficado ou descido?" + "Comenta A ou B" grande na tela, com A e B lado a lado. Pausa de 0,66 s aos 54,3 s cai antes de "Do outro lado da rua" — respeitar esse respiro.
- **Ação:** protagonista olha para o outro lado da rua, congela. O farol pisca. Corte para o cartão final, que fica na tela até o fim (últimos 3 s).
- **Câmera:** plano aberto parado por 2 s no prata piscando (é o susto final, pode ficar parado aqui), depois push-in lento no cartão CTA. É a única "parada" permitida — e mesmo assim com o farol piscando como movimento.
- **Luz:** farol do prata como única luz forte nesta cena + fill azul. O pisca-pisca tem que ser visível e legível no celular.
- **SFX:** *pisca-pisca* do farol (2x, sincronizado com o flash) + silêncio no CTA. Nada depois do CTA — o vídeo termina no cartão.

---

## 2. Legendas por cena (1–2 palavras por vez, sincronizadas com a voz)

- Cenas 1–3: legenda palavra a palavra, sem frase inteira na tela.
- Cena 4 (A/B): a legenda é o próprio cartão — não duplicar a legenda falada por cima do cartão.
- Cenas 5–8: manter 1–2 palavras; nas falas rápidas ("Ele acelera. O prata também.") não juntar as duas frases numa legenda só.
- Cenas 9–12: mesma regra. "Desce." é uma legenda sozinha, 1 palavra, 1 s na tela.
- Revisão obrigatória antes do render: ler todas as legendas em voz alta. Erros do Chernobyl que não podem voltar: `DENUCLEATOR`, `DEÇA`, `EM BAIXO`.

## 3. Checklist final — cenas escuras (fazer antes do render)

- [ ] Cena 1: rosto do protagonista legível com brilho em 50%? Motorista em sombra, mas olhos visíveis?
- [ ] Cena 2: carro prata visível só pelo farol? A piscada é legível?
- [ ] Cena 3: rosto do protagonista legível com luz de teto + celular? Retrovisor legível?
- [ ] Cena 5: interior legível com postes passando? Celular legível?
- [ ] Cena 6: **RISCO MÁXIMO** — prata de farol apagado legível? Rim light azul + poste atrás dele presentes? Travas visíveis?
- [ ] Cena 7: retrovisor legível? Rua passando não vira borrão preto?
- [ ] Cena 8: tela do celular legível? 3 cartões legíveis?
- [ ] Cena 9: posto é a cena mais clara do vídeo?
- [ ] Cena 10: prata visível até sumir? Trava destravando visível?
- [ ] Cena 12: pisca do farol visível do outro lado da rua?
- [ ] Nenhum plano parado mais de 3 s, exceto o susto final da cena 12 (2 s, com farol piscando)?
- [ ] Câmera em movimento em pelo menos 80% do vídeo?

## 4. Checklist de continuidade — o carro prata (o erro mais fácil deste vídeo)

| Cena | Onde está o prata | Faróis | Distância |
|---|---|---|---|
| 2 | Parado na rua, atrás do carro do app | Piscando (2x) | Longe |
| 3 | Não aparece | — | — |
| 5 | Não aparece | — | — |
| 6 | Colado na janela traseira | **APAGADOS** | Perto |
| 7 | Acompanhando atrás | Apagados | Média, mantendo distância |
| 9 | Ao fundo, passando reto pelo posto | Acesos (normais) | Longe |
| 10 | Passa reto e some na noite | Acesos, sumindo | Longe → some |
| 12 | Do outro lado da rua, parado | Piscando (2x, igual à cena 2) | Longe |

Regras de continuidade:
- [ ] É o MESMO modelo 3D prata em todas as cenas. Não trocar o modelo entre cenas.
- [ ] Faróis apagados SÓ nas cenas 6 e 7. Em todas as outras em que aparece, faróis acesos ou piscando.
- [ ] A piscada é sempre 2x, igual na cena 2 e na cena 12 (é o loop — o espectador tem que reconhecer).
- [ ] O prata nunca aparece de dia, nunca muda de cor, nunca tem placa legível.
- [ ] O carro do app é sempre o modelo escuro, nunca prata — os dois carros nunca podem ser confundidos.
- [ ] Posição: cena 6 é a única em que o prata está "colado". Nas outras, longe ou média distância.

## 5. Checklist de continuidade — personagens e cartão A/B
- [ ] Protagonista com a mesma roupa e mesmo asset em todas as cenas.
- [ ] Motorista sempre de costas ou em sombra parcial, nunca com o rosto claro.
- [ ] Cartão A/B (cena 4) com o mesmo layout do cartão final (cena 12): A à esquerda / em cima, B à direita / embaixo, mesmas cores e fonte.
- [ ] Selo `HISTÓRIA DE FICÇÃO` só no topo, só uma vez, pequeno — não repetir no rodapé nem no final.
- [ ] Celular: mesmo modelo, mesma tela de app em todas as cenas. Mensagem da cena 6: "Tô logo atrás de vocês." Mensagem da cena 11: "Seu motorista chegou."

## 6. Ordem de produção no Claude Code (não pular)
1. Aprovar este storyboard.
2. Render de teste em baixa resolução das cenas 6 (a mais escura) e 9 (a mais clara). Olhar no celular com brilho em 50%.
3. Ajustar fill azul se qualquer frame falhar no teste de luz.
4. Render final 1080x1920, 30 fps + narração 62,1 s + legendas palavra a palavra + SFX.
5. QA da seção 9 do CLAUDE.md antes de postar.

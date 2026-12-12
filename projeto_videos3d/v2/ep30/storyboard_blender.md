# V30 — storyboard_blender.md (12 cenas, tempos da narração final de 63,0 s)

Motor: objetos modelados no Blender + cena em código (Remotion + three.js), câmera contínua por passagem de bastão (`ESTILO.md` §10/§11). Visual realista PBR/HDRI (§14), só o carteiro é desenhado (flat 2D, cabeça redonda, olhos de ponto, contorno grosso; nunca de perfil, §15).
**Cor principal do episódio:** ocre/terracota (pedra da Drôme) + céu azul de fim de tarde. Verde só no detalhe (folhas, quepe). Uniforme do carteiro: azul-marinho com bolsa de couro.
**Luz:** sol baixo e quente + sombras azul-roxo, nunca pretas. Cenas noturnas: lampião a óleo como luz principal + fill azul fraco constante.
**Selo:** `HISTÓRIA DE FICÇÃO • FATOS REAIS`, pequeno, no topo, 0,25–3,4 s, uma vez.
**Cartões:** A/B 12,6–19,6 s (termina quando começa "Ele leva", 19,6 s; ajuste do usuário, sem sobreposição) (3D desfocado atrás); CTA 59,6 s até o fim. Legendas escondidas nesses trechos.
Nenhum logo nem peça da marca Lego na tela.

| # | Tempo (s) | Narração | Cenário / ação | Câmera | Luz |
|---|---|---|---|---|---|
| 1 | 0,0–3,5 | "Ele tropeçou numa pedra. E decidiu construir um castelo." | Estrada de terra no campo. O carteiro tropeça (1,1 s, no "pedra"), olha para trás e levanta uma pedra de formato estranho. | Baixa, rente ao chão, push-in rápido na pedra; no "castelo" um sopro de poeira dourada. | Sol baixo, contraluz quente, poeira em feixe. |
| 2 | 3,5–6,4 | "Um carteiro na França, na sua rota de todo dia." | Ele anda pela rota: vilarejo de pedra, colinas, caixa de correio. | Travelling lateral junto com ele (ele anda, a câmera anda). | Tarde quente, sombras azul-roxo nas paredes. |
| 3 | 6,4–9,5 | "Por 33 anos, ele vai construir um palácio sozinho." | Plano do jardim vazio com o contorno fantasma do palácio (silhueta translúcida); "33 ANOS" na legenda. | Grua subindo devagar do carteiro até o jardim. | Fim de tarde. |
| 4 | 9,5–12,6 | "Ele sonhava com esse palácio há anos, em segredo." | Interior da casa: ele à mesa, desenhando à luz da janela; esconde o papel quando alguém passa. | Push-in lento por cima do ombro (sem perfil do rosto). | Luz da janela + fill azul. |
| 5 | 12,6–19,6 | "E se fosse você? A: ... B: ..." | Cartão A/B sobre a cena 1 congelada e desfocada (pedra na mão). "B: LEVA A PEDRA PRA CASA" pulsa no "casa". | Órbita lenta ao redor da pedra (desfocada). | Igual à cena 1. |
| 6 | 19,6–24,8 | "Ele leva. Todo dia ... bolso, cesto, carrinho de mão." | 3 passagens rápidas: pedra no bolso (21,9) → cesto nas costas (23,0) → carrinho de mão cheio (24,1). | Passagem de bastão: câmera segue a pedra de um recipiente para o próximo; ~1,7 s por plano. | Dia, sol mais alto a cada passagem (tempo passando). |
| 7 | 24,8–28,4 | "Os vizinhos riem: velho louco enchendo o jardim de pedras." | Dois vizinhos na cerca, rindo e apontando; o jardim com montes de pedra. | Câmera passa por trás dos vizinhos e revela o carteiro ao fundo, trabalhando. | Tarde. |
| 8 | 28,4–32,9 | "Ele não para. Anda o dia todo, carrega tudo nas costas e volta no escuro." | Estrada no crepúsculo, ele com o cesto pesado, curvado. | Câmera baixa recuando na frente dele; céu passa de laranja a azul. | Crepúsculo; fill azul constante no personagem. |
| 9 | 32,9–36,1 | "À noite, com a lanterna, ele empilha pedra por pedra." | Jardim à noite, lampião a óleo no chão, ele assenta pedra sobre pedra; o muro cresce. **Cena mais escura: teste de luz obrigatório.** | Push-in lento + leve órbita (nunca parada > 3 s). | Lampião quente como luz principal + fill azul fraco + lua. |
| 10 | 36,1–45,9 | "Você vê: sem dinheiro nem faculdade ... cartões que entregava ... Lego sem manual ..." | Cartões-postais (templos, mesquitas, castelos) voam da bolsa e viram paredes de pedra; peças-pedra se encaixam sozinhas "sem manual" (blocos genéricos de pedra). | 3 planos de ~3 s: bolsa → cartões no ar → blocos se encaixando. | Volta à luz de fim de tarde, quente. |
| 11 | 45,9–56,9 | (pausa 1 s) "Anos depois, o jardim virou um palácio. Hoje, monumento da França. Milhares visitam todo ano. O louco tinha razão." | Revelação do Palais Idéal pronto, enorme e detalhado; depois o mesmo lugar hoje, cheio de visitantes. No "razão", os vizinhos velhos de boca aberta. | Grua longa subindo e abrindo (respiro de ~10 s), sem corte duro. | Pôr do sol dourado, o palácio aceso. |
| 12 | 56,9–63,0 | (pausa 0,5 s) "Então ele construiu o próprio túmulo. E você, teria levado a pedra? Comenta A ou B." | Cemitério de pedra: o carteiro, já velho, assenta a última pedra do próprio túmulo, no mesmo estilo do palácio. Última imagem: o túmulo pronto ao entardecer. CTA por cima a partir de 59,6 s. | Push-out lento do túmulo. | Último sol + sombras azul-roxo. |

## Assets
- Reutilizar: personagem principal (`assets/personagem_principal`), ambiente PBR/HDRI de campo das cenas anteriores.
- Novos: carteiro (roupa azul-marinho + quepe + bolsa), pedra estranha, cesto, carrinho de mão, Palais Idéal em 3 estágios (muro, meio, pronto), túmulo, cartões-postais, vizinhos (2), lampião a óleo.

## Testes antes do render (nada do V30 renderiza sem aprovação)
1. Frames de teste em baixa resolução: cena 1 (hook) e cena 9 (noturna), também na versão com brilho 50% (`brilho50.py`, média > 30, quase preto < 40%).
2. Simulação de câmera: nenhum plano parado > 3 s; câmera em movimento ≥ 80%.

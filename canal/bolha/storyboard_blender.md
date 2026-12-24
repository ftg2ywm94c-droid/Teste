# Storyboard: o que acontece por dentro de uma bolha no pé? 🦶

- **Áudio:** `som/voice.wav`, 33,9 s, 95 palavras, voz fixa do canal (Mark). "Mas" aos 3,77 s.
- **Duração:** ~34,5 s (voz + ~0,6 s de loop no fim). Música calma (~105 BPM) abaixo da voz do primeiro ao último frame + efeitos reais (passos na calçada, rangido do tênis, estalo fino das ligações, líquido enchendo).
- **Pipeline nova (skill zack-history-short, Blender 5.2.6):** personagem humano realista NOVO feito com MPFB (pele com poros, rugosidade, subsurface fino, íris realista), andando com **captura de movimento real (CMU)** e pés travados no chão por IK. Render Cycles aqui na máquina: 720x1280 + denoise, ampliado para 1080x1920.
- **Mundo:** uma calçada de bairro brasileiro de dia (pedra portuguesa clara, muro pintado, árvore), luz de sol suave. A câmera viaja: corpo inteiro → calcanhar → dentro do tênis (translúcido) → corte transversal da pele do calcanhar → de volta ao pé andando. **Zero cortes duros**; a entrada e a saída do corte são mergulhos com dissolve (como nos pontos e na jararaca).
- **Uma ideia, 5 passos:** atrito desliza as camadas → as ligações entre células se soltam por dentro → o vão enche de líquido → o teto vira curativo → pele nova cresce, o líquido some e a pele velha sai.

## Personagem (novo, só deste vídeo)
- Mulher brasileira de ~25 anos, pele morena, cabelo escuro preso (rabo de cavalo, mecha balança com o passo = movimento secundário), camiseta verde-água, short jeans, **tênis branco novo sem logo**, meia soquete.
- Andar: clipe `walk` (CMU 08_01) com `plant=True` (pés plantados, sem deslizar). Rosto só aparece de 3/4 no plano aberto; sem close no rosto.

## Cores fixas no vídeo inteiro

| Elemento | Cor |
|---|---|
| Tênis | branco, sola cinza-clara, sem logo |
| Pele por fora | tom moreno quente com poros; calcanhar levemente avermelhado no atrito |
| Camada de cima (córnea) | amarelo-pálido translúcido, grossa |
| Camadas de baixo (epiderme viva) | rosado-claro, células visíveis |
| Ligações entre células | fios finos rosados que esticam e se soltam |
| Derme e vasinhos | rosa mais forte com vasinhos vermelhos |
| Líquido da bolha | amarelo-claro transparente (a fonte diz claro; nunca vermelho) |
| Pele nova | rosa-vivo |
| Pele velha seca | branco-amarelado opaco, rachando |

## Rótulos e legendas
- **Rótulos:** no máximo 1 — "pele nova" aos 23,1 s (cena 7). Se a cena se ler sem ele, sai.
- **Número exato único:** "em um dia" (só na narração/legenda).
- **Legendas:** palavra por palavra, 2–3 palavras por vez, branco negrito com contorno preto, na faixa segura, fora do calcanhar e da bolha.

## Cenas

| # | Tempo | Narração | Câmera | Ação / processo | Luz |
|---|---|---|---|---|---|
| 1 **GANCHO** | 0,00–3,77 | "Isso é o que acontece por dentro quando você faz uma bolha no pé." | Plano médio acompanhando a moça de 3/4 de trás (35 mm), desce em grua até o calcanhar direito, sem corte | Ela anda (mocap, pés plantados). Aos ~2,5 s o tênis fica translúcido e aparece o calcanhar subindo e descendo contra o fundo do tênis; o calcanhar está avermelhado | Sol de dia, quente, fill azul do céu; rim light no tênis |
| 2 | 3,77–6,43 | "Mas o atrito não rasga a pele por fora." | Push-in lento no calcanhar dentro do tênis translúcido (60 mm), drift suave | A cada passo o calcanhar sobe e desce 1–2 cm contra o tênis; a superfície da pele continua lisa e inteira, com poros | Sol + luz própria suave dentro do tênis (nada escuro) |
| 3 | 6,43–8,12 | "Ele rasga por dentro." | Mergulho com dissolve para dentro do calcanhar: aparece o corte transversal | Corte limpo da pele: camada de cima grossa, camadas vivas, derme com vasinhos, gordura embaixo. O tênis segue como superfície em cima | Luz de estúdio dentro do corte, rim de contorno, sombras nunca pretas |
| 4 | 8,12–13,81 | "A cada passo, as camadas de cima escorregam sobre as de baixo, até se soltarem." | Push-in na faixa entre as camadas, câmera acompanha o vai-e-vem com atraso | No ritmo dos passos, as camadas de cima deslizam para frente e voltam; as ligações entre as células esticam (com easing) e se soltam uma a uma; abre um vão fino | Mesma luz |
| 5 | 13,81–17,67 | "O vão se enche de líquido: a parte clara do seu sangue." | Leve recuo para ver o vão inteiro | Os vasinhos da derme soltam líquido amarelo-claro que escorre e enche o vão; o teto estufa e vira a bolha (aceleração natural, sem pop) | Mesma luz + brilho no líquido |
| 6 | 17,67–21,85 | "A pele de cima não estoura. Ela vira um curativo natural." | Recuo até ver a bolha inteira com o tênis em cima | O tênis continua esfregando por cima; o teto grosso afunda um pouco e volta, sem romper; o líquido protege a base | Mesma luz |
| 7 | 21,85–26,57 | "Embaixo dela, em um dia, células novas já estão se multiplicando." | Mergulho até o fundo da bolha, drift lateral | Na base, células se dividem em duas (com easing), uma camada nova rosa-viva cresce. A luz ambiente muda de dia → noite → dia rápido (o "um dia"), discreta | Luz alterna quente/fria suave, nunca escura |
| 8 | 26,57–29,43 | "Aos poucos, o líquido é absorvido." | Câmera sobe devagar | O líquido baixa e volta para a derme; o teto desce e encosta na pele nova | Mesma luz |
| 9 **PAYOFF** | 29,43–34,5 | "E a pele velha seca e sai, com pele nova pronta no lugar." | Pull-out: sai do corte com dissolve, volta ao calcanhar por fora e sobe até a moça andando (fecha o loop com a cena 1) | A pele velha fica opaca, racha e solta em lascas que caem (gravidade); embaixo, pele nova lisa. Fora: calcanhar curado no tênis, ela continua andando | Volta ao sol da cena 1 |

- **Cena do gancho:** 1. **Cena mais escura:** 2 (calcanhar dentro do tênis translúcido). Antes do render final faço frame de teste dessas duas e meço o brilho a 50%.
- **Cortes duros:** zero (2 mergulhos com dissolve).
- **Nova imagem a cada ~3 s:** sim; nenhum plano parado mais de 3 s.

## Movimento e física (Seção 6)
- `assets/personagem_raiox.blend` com `acao_caminhar_corrigida` **não existe no repositório** (os vídeos anteriores só mostravam pernas). Aqui uso captura de movimento real (CMU), que tem joelho dobrando, quadril subindo e descendo, braços em oposição, tronco girando, easing e follow-through de gente de verdade, mais IK nos pés para não deslizar. Passo o checklist da Seção 6 inteiro numa prévia em velocidade real antes do render.
- O vai-e-vem do calcanhar no tênis e o deslizar das camadas no corte ficam sincronizados com os passos da caminhada.
- Líquido escorre e enche aos poucos; lascas de pele caem com gravidade; nada atravessa nada (pé dentro do tênis conferido nos frames de teste).

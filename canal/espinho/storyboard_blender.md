# Storyboard Blender — Espinho quebrado (31,6 s, voz Mark, narração cortada aprovada)

Blender 5.2.6, Cycles. Unidade 1 = 1 cm. Dois lugares de um mundo só: **A** = polpa do dedo (mão MPFB aprovada da farpa) + espinho de limoeiro;
**B** = corte da pele em BX (epiderme + derme, sem gordura/músculo/osso). A câmera passa de A para B mergulhando no ponto de entrada (fusão de 0,4 s, nunca corte seco).
Fundo: laboratório limpo (gradiente cinza-azulado claro). Rótulos: 0. Número exato: 0.

**Cena do gancho:** 1. **Cena mais escura:** 4 (corte profundo, células em volta do fragmento) — teste no celular a 50%.

| # | Tempo | Narração (palavra por palavra) | Mundo / câmera | Ação e física de contato | Som |
|---|---|---|---|---|---|
| 1 | 0,00–3,64 | "Você encosta no espinho do limoeiro e ele fura sua pele." | A. Macro lateral (lente 48), espinho vertical, galho embaixo, polpa no alto. Push-in lento. | O dedo desce; a pele afunda em cone antes de furar (shape key `cone`, 0→1 em 1,2 s, slow-in); a ponta entra no fundo da covinha (contato sem atravessar até o rompimento). Gotinha mínima de sangue só depois do furo. | toque seco + "tic" da pele cedendo |
| 2 | 3,94–8,17 | "Mas, quando você puxa a mão, a ponta quebra e fica lá dentro." | A. Câmera acompanha a haste descendo, chega perto da face de fratura (lente 100). | Antecipação: o dedo aperta 0,1 s antes de puxar. A haste sai com o galho, mostra a face fibrosa; a ponta fica na pele (só um pontinho escuro na superfície). A covinha volta com follow-through. | estalo fibroso da madeira |
| 3 | 8,47–13,88 | "Por dentro, mais sangue chega, a região incha, esquenta e fica vermelha." | A→B mergulho no ponto de entrada; corte com o fragmento no canal, capilar ao lado (lente 34). | Capilar dilata (raio 0,045→0,06), glóbulos correm mais rápido, a derme ganha tom vermelho-quente; o bloco incha (Z da superfície sobe). | pulso grave + fluxo |
| 4 | 14,18–20,35 | "Células de defesa cercam o pedaço e tentam engolir, mas não conseguem dissolver o fragmento." | B. Push-in em arco até o fragmento. | Células saem do capilar, chegam pelo tecido e se achatam contra a madeira (membrana achata, nunca atravessa — check_contact célula×fragmento); tentam envolver, o fragmento fica intacto. | bolhas orgânicas suaves, cada uma diferente |
| 5 | 20,65–25,66 | "O inchaço empurra o fragmento devagar para cima, até a superfície da pele." | B. Recuo para ver as camadas inteiras. | O fragmento sobe pelo canal em 3 passos com easing; a epiderme estufa por cima sem romper (shape do bloco). | rangido baixo de tecido em 3 passos |
| 6 | 26,16–31,33 | "Se ele não sair, seu corpo o isola num nódulo que pode escondê-lo por meses." | B→A: volta ao dedo, a mesma posição do gancho (loop). | Variante: anéis de cápsula (material `capsule` aprovado da farpa) fecham em volta do fragmento no corte; volta ao dedo com um nódulo discreto sob a pele no ponto de entrada. | tom final suave |

## Checagens previstas
- `tools/check_contact.py` em todo quadro (a cada 3): espinho×polpa (liberado só depois do furo, com caminho aberto), fragmento×derme fora do canal, células×fragmento, células×células, câmera×geometria.
- Brilho a 50%: `canal/bolha/brilho50.py`, < 11% quase preto por quadro.
- Legendas 1–2 palavras (59 blocos, `caps.json`), faixa inferior segura, nunca sobre o espinho.

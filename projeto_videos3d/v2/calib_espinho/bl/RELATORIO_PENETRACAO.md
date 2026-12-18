# Teste de penetração — calibração C1 (NÃO POSTAR)

Seção 15 do CLAUDE.md: reprova acima de 2 cm em qualquer quadro.
Método: caixas analíticas do cenário + malha BVH de cada carro (dentro da caixa local do carro); agente com cápsula no corpo, pontos nas pernas e esfera na cabeça; folga do pé ao chão; carro × asfalto, carro × meio-fio e carro × carro.

| Quadro | Maior penetração | Onde | Folga pé–chão | Acima de 2 cm |
|---|---|---|---|---|
| 8 s (q08) | 0,45 cm | pneu do carro verde × asfalto (amassado do pneu) | 0 cm | nenhum |
| 11 s (q11) | 0,45 cm | pneu do carro vermelho × asfalto (amassado do pneu) | 0 cm | nenhum |

Resultado: **APROVADO** nos dois quadros. Erros que o teste pegou e foram corrigidos antes: pneus 9,45 cm dentro do asfalto, táxi 7,5 cm dentro do meio-fio e pé flutuando 1 cm.

## Rodada 2 (carro mais perto, atrás do agente)

O teste pegou a lataria do carro vermelho 3,8 cm dentro da calçada e do meio-fio no quadro de 11 s. O carro foi afastado 15 cm para a rua e o teste rodou de novo:

| Quadro | Maior penetração | Onde | Folga pé–chão | Acima de 2 cm |
|---|---|---|---|---|
| 8 s (q08) | 0,45 cm | pneu × asfalto | 0 cm | nenhum |
| 11 s (q11) | 0,45 cm | pneu × asfalto | 0 cm | nenhum |

Resultado: **APROVADO**.

## Rodada 3 (18/12/2026): personagem antigo com colete e quepe da referência, sol mais atrás, agente do q08 fora do meio-fio
- q08: maior penetração 0,45 cm (carro verde × asfalto); pés × chão 0,00 cm; nada acima de 2 cm.
- q11: maior penetração 0,45 cm (carro vermelho × asfalto); pés × chão 0,00 cm; nada acima de 2 cm.
- Aprovado no critério da Seção 15.

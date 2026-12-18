# Espinho (C1, calibração, NÃO POSTAR) — regras

Cada nota do Bruno vira regra numerada; o que dá para medir vira checagem em `checks.ts` (ou medição no render).

1. Usar o kit por completo: personagem, fluxo do SKILL.md, checadores, revisor separado. (18/12/2026)
2. Cenário e objetos modelados no Blender (`blender/cenario.py` → GLB); o personagem é o do kit. (18/12/2026)
3. Replicar os quadros de 11 s e 8 s da referência ("The Spike Effect") traduzidos para português, na mesma qualidade.
   Medição: L50/L90/C50/C90 e famílias de cor contra a referência (lab.py), relatório junto da prévia.
4. Todo texto do cenário em português; nenhuma marca ou logotipo real.
5. Física de contato (CLAUDE.md §15): nada atravessa nada; pé de apoio plantado; ponta do pé livre tocando a calçada;
   ≥ 3 cm de ar entre o agente e carro, poste e placas → `checks.ts`. Objeto apoiado na superfície real (cone no asfalto fica a 0, na calçada a 0,15 m).
6. Câmera sempre deslizando (≤ 8 % de quadros parados), sem corte, campo vertical ≥ 70° (look_and_light §3) → `checks.ts`.
7. Legenda palavra a palavra de 1-2 palavras, na faixa segura abaixo do personagem (CLAUDE.md §0 item 8).
8. Toda mensagem ao Bruno em português.
9. Nenhum render final sem aprovação explícita do Bruno.

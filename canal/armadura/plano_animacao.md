# Armadura — plano da animação (mundos e fusões)

Mesma estrutura do cachalote: cada mundo é um script retomável (`bl/anim_<mundo>.py`), renderizado por cena; os mundos se ligam por fusões curtas (sem corte seco). Render final direto em 720x1280, 11 amostras + denoise, ampliado para 1080x1920 (Bruno, 29/12: sem rascunho 540x960). O render só começa depois que o cachalote terminar.

| Mundo | Beats | Tempo (s) | Script | Situação |
|---|---|---|---|---|
| E1 — peitoral por fora | 1–2 | 0,00–5,60 | `anim_E1.py` | animado; câmera PASSOU; contato PASSOU (56 quadros) |
| S — corte do peito | 3–5 | 4,90–17,50 | `anim_S.py` | a fazer: placa curva com a lâmina na tangente, descida ao acolchoado, golpe repetido (placa afunda 1–2 mm, acolchoado comprime e volta) |
| E2 — por fora de novo | 6–8 | 16,90–29,20 | `anim_E2.py` | a fazer: lâmina recua, manopla fecha na lâmina, braço sobe (antecipação) e a fresta da axila abre |
| X — corte da axila | 9 | 28,60–32,50 | `anim_X.py` | a fazer: ponta encosta na malha, anéis afastam de leve, para no contato |

Fusões: E1×S 4,90–5,50 · S×E2 16,90–17,50 · E2×X 28,60–29,20.

Desvios em relação ao storyboard (a relatar ao Bruno):
- A abertura do corte (beat 3) e o fechamento (beat 6) são fusões durante o movimento de câmera, não as bordas se afastando em 3D.
- Deslocamentos de câmera menores que os metros do storyboard (escala macro real, ~1 m da câmera ao peito); palavras de chegada mantidas.
- Aço com marcas de martelo e tom mais escuro (forjado, não cromo); corte com células irregulares, músculo com fibras, pulmão esponjoso.

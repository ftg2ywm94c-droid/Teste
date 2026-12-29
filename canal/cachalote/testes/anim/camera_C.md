# Câmera numérica — cachalote, mundo C

Curvas: pico = cubic-bezier(0.825, 0, 0.15, 1) · pico suave = (0.695, 0, 0.29, 1) · freio = (0.35, 0, 0, 1). Nenhum movimento linear.
Escala = tamanho aparente do assunto (lente ÷ distância), 1,00 no começo do movimento. Deslocamento em % da distância até o alvo. Deslize: → direita, ← esquerda.

## C (estômago) (25,00–36,30 s)

| # | Início→chegada (s) | Palavra de chegada | Movimento | Curva | Escala | Deslocamento | Deslize | Sobreposição com o anterior |
|---|---|---|---|---|---|---|---|---|
| 1 | 23,70→29,04 | "engolida" | M6 pull-out de revelação: a câmara fechando em volta dele | freio | 1,00→0,83 | 20% | → | — |
| 2 | 27,90→31,74 | "seguinte" | M7a desce até a dobra: aparece a câmara seguinte | pico suave | 1,00→0,56 | 95% | ← | 1,14 s |
| 3 | 31,00→35,33 | "digerido" | M7b abre nas duas câmaras (ácido ao lado, ele parado) | pico suave | 1,00→0,74 | 36% | → | 0,74 s |
| 4 | 34,20→37,40 | "(fim)" | D7 deriva final (segue depois do último quadro) | pico suave | 1,00→1,05 | 3% | ← | 1,13 s |

Teste de velocidade (mínimo entre dois picos ÷ menor pico; passa entre 10% e 85%):

| Pico 1 (s) | Pico 2 (s) | Mínimo entre eles (s) | Razão | Resultado |
|---|---|---|---|---|
| 26,37 | 27,60 | 27,47 | 82% | passa |
| 27,60 | 29,77 | 27,87 | 53% | passa |
| 29,77 | 33,13 | 31,50 | 11% | passa |
| 33,13 | 35,80 | 34,87 | 17% | passa |

Maior intervalo entre picos: 3,37 s (limite 3,5 s) — passa.

Velocidade mínima: 0.009/s aos 34,90 s (1% do pico 1.122/s aos 29,77 s) — a câmera nunca para (limite 0,008/s = deriva de ~0,8%/s).


**Resultado: PASSOU**

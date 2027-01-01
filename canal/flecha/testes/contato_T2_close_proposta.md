# Contato — T2_close (tecido, haste, câmera)

Tolerância de penetração: 0.3 mm. Quadros medidos: 1.

**Resultado: PASSOU** — nenhum atravessamento, nenhuma folga, câmera sempre fora da geometria.

## Pior valor por item

| tipo | item | pior (mm) | quando |
|---|---|---|---|
| cam | Calca | 502.2 fora  | 2.17 s |
| cam | Camiseta | 179.8 fora  | 2.17 s |
| cam | Flecha_haste | 58.9 fora  | 2.17 s |
| cam | Raio_body | 181.4 fora  | 2.17 s |
| par | camiseta × corpo | 0.0   | 2.17 s |
| par | camiseta × haste | 0.0   | 2.17 s |
| par | fiapos × haste | 0.0   | 2.17 s |
| par | menisco de sangue × haste | 0.0   | 2.17 s |
| par | sangue escorrendo × camiseta | 0.0   | 2.17 s |

- Menisco de sangue × camiseta (interseção de triângulos, lâmina aberta): **0** cruzamentos — PASSOU

## Autocolisão do personagem — T2_close (quadro 65)

- Pares de partes testados (não vizinhas, corpo × corpo × roupa): 10
- Atravessando: **0**
- Resultado: **PASSOU**

- Folga mão direita × haste: **115.0 mm** (não toca, como pede o beat)
- Tecido simulado: 0.62 s por quadro de simulação; pino na gola/ombros e na borda do furo, barra e mangas livres

# Contato — T2 (tecido, haste, câmera)

Tolerância de penetração: 0.3 mm. Quadros medidos: 1.

**Resultado: FALHOU em 2 medições** (refazer o trecho antes de mostrar ao Bruno):

-   2.17 s (quadro 65): camiseta × corpo — 1.42 mm dentro de CorpoColisao
-   2.17 s (quadro 65): camiseta × haste — 2.69 mm dentro de Flecha_haste

## Pior valor por item

| tipo | item | pior (mm) | quando |
|---|---|---|---|
| cam | Calca | 1091.8 fora  | 2.17 s |
| cam | Camiseta | 943.4 fora  | 2.17 s |
| cam | Flecha_haste | 656.4 fora  | 2.17 s |
| cam | Raio_body | 916.7 fora  | 2.17 s |
| par | camiseta × corpo | 1.42 CorpoColisao  | 2.17 s |
| par | camiseta × haste | 2.69 Flecha_haste  | 2.17 s |
| par | fiapos × haste | 0.0   | 2.17 s |

## Autocolisão do personagem — T2 (quadro 65)

- Pares de partes testados (não vizinhas, corpo × corpo × roupa): 10
- Atravessando: **0**
- Resultado: **PASSOU**

- Folga mão direita × haste: **115.0 mm** (não toca, como pede o beat)
- Tecido simulado: 1.34 s por quadro de simulação; pino na gola/ombros e na borda do furo, barra e mangas livres

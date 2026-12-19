# Roteiro de câmera · A varanda cai

**Tomada mais difícil:** batida 6, o desastre. Muita coisa precisa acontecer no tempo certo em 7 segundos: o corvo chega e pousa,
a cornija racha e cai, a neve passa POR CIMA do muro e cobre o hotel até sobrar a chaminé, tudo sem corte.
Se o público não entender a geografia (cume → cornija → muro → hotel), a piada da explicação não funciona.

- Nome da tomada: `queda`
- Narração de 31,0 a 38,2 s (corte antes de "Espera," em 38,30). `audio_start = 31.0`, então tempo da cena = narração − 31,0.
- 7,2 s = 216 quadros a 30 fps. Luz `alpine`, céu limpo depois do vento.

## Onde a câmera começa (composição)
Plano aberto, de baixo, do lado do vale, olhando para cima. Num quadro só, de baixo para cima: o **muro** cinza no terço de baixo,
o **Grand Hotel** (placa SILENCE, varanda com hóspedes tomando café) no meio, e a **cornija** (a "varanda de neve") saindo do cume
no terço de cima, projetada no vazio, bem em cima do hotel. Céu azul no topo.

## O que seguimos
1. O **corvo**, até ele pousar na ponta da cornija.
2. A **neve que cai** (o bloco que se solta e a nuvem de pó). A câmera desce junto e passa à frente dela.
3. O **hotel**, até sobrar só a chaminé.

## Onde a câmera está em cada palavra-chave

| Palavra | Narração | Cena | Quadro | Câmera / imagem |
|---|---:|---:|---:|---|
| (início) | 31,000 s | 0,000 s | 0 | Plano aberto de baixo: muro, hotel e cornija no mesmo quadro. Quase parada, sobe devagar. |
| "corvo" | 32,263 s | 1,263 s | 38 | A câmera sobe e se aproxima da cornija. O corvo entra pela direita, pequeno, batendo as asas. |
| "pousa" / "ponta." | 32,600 a 33,436 s | 1,600 a 2,436 s | 48 a 73 | Close na ponta da cornija. O corvo pousa e a ponta afunda um pouco. Câmera quase parada: é a calma antes da queda. |
| "quebra," | 34,074 s | 3,074 s | 92 | Uma rachadura corre pela base da cornija. O corvo sai voando. A câmera começa a cair junto com o bloco. |
| "voa" → "muro," | 34,678 a 35,781 s | 3,678 a 4,781 s | 110 a 143 | A câmera cai ao lado da neve. Em "muro," (35,398 s, quadro 132) a borda de cima do muro cruza a parte de baixo do quadro com a neve passando POR CIMA dele. |
| "hotel" | 36,083 s | 5,083 s | 152 | A câmera já está à frente da neve, olhando para trás: varanda do hotel, hóspedes com as canecas, a nuvem chegando. |
| "chaminé" | 36,652 s | 5,652 s | 170 | A nuvem cobre tudo. A câmera recua e sobe enquanto o pó assenta. |
| "vez." | 37,488 a 37,929 s | 6,488 a 6,929 s | 195 a 208 | O pó baixa e aparece o campo de neve liso. |

## Quadro final (38,2 s, quadro 215)
Campo de neve liso. No centro, só a **chaminé de tijolos vermelhos** para fora (a mesma imagem do fim da parte 1),
com a pontinha do muro aparecendo ao fundo. O **corvo pousa na chaminé**. Quadro parado, pronto para o corte em "Espera,".

## Um teste visível de sucesso
No quadro de **"muro," (35,398 s, quadro 132)**, o muro e a frente da neve aparecem **no mesmo quadro**, e a neve está **acima**
da borda do muro. Se a neve parecer atravessar o muro, ou se o muro sumir do quadro antes da neve chegar, a tomada falhou.

## O que fica fixo
A narração e os tempos do `words.json` (travados). Nenhuma palavra muda de lugar para caber na imagem.

## Comandos
```sh
python -m engine still /home/user/Teste/stories/portas-no-cume --at 0 1.263 2.2 3.074 4.398 5.083 5.652 7.17
python -m engine render /home/user/Teste/stories/portas-no-cume --shot queda --quality draft
python -m engine sheet /home/user/Teste/stories/portas-no-cume/out/draft.mp4
```

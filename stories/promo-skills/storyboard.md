# Promo das skills (30 s): storyboard com câmera numérica

Exceção única de formato (Bruno, 02/01/2027): propaganda, fora da grade do canal. NÃO POSTAR. Render final só com ok.
Ferramenta: animated-shorts-kit. Personagem principal: `youngman` (chapéu de palha, camisa amarela), do próprio kit, no lugar do Rafael.
Voz: Luciano, 1,0x, texto integral; fala de 0,25 s a 28,98 s. 900 quadros a 30 fps; o último segundo (29,0–30,0) fica congelado.

`look` = ponto mirado (m), `az`/`el` = giro e inclinação (graus), `d` = distância (m). Altura medida da lente em todos os quadros: 2,2 a 2,8 m.

| Beat | Tempo | O que acontece | Câmera (início → fim) | Movimento | Curva |
|---|---|---|---|---|---|
| 1 Gancho | 0,0–4,4 | Surpreso, mão no celular gigante; a tela toca este mesmo vídeo. "FEITO PELO CELULAR" | look 0,30/1,06/0,50 → 0,32/1,02/0,50; az −9 → 5; el 19 → 21,5; d 4,7 → 3,55 (escala 1,00 → 1,35) | 3,2 s, chega em "celular" | pico suave |
| 2 Problema | 4,4–9,3 | PC desligado e prancheta vazia; balança a cabeça; o PC some em fumaça depois de "gamer", a prancheta depois de "desenhar" | look 0/0,92/0,3 → 0/0,90/0,4; az −12 → 11; el 18 → 19; d 5,7 → 4,9 (1,00 → 1,19) | órbita de 23° em 3,6 s | pico suave |
| 3 Solução | 9,3–17,6 | Joga a caixa SKILLS na janela de chat; saem personagem, cenário, câmera e legenda, cada um na sua palavra | az 14 → 8 → −4; el 18 → 16 → 20,5; d 4,3 → 5,6 → 4,2 (abre para 0,77 e fecha em 1,05) | 1,6 s até "Claude" + 3,4 s até "legenda" | pico suave |
| 4a Rua | 17,6–18,6 | Mulher assustada, vulto de chapéu atrás, noite | az 84 → 88; el 15 → 16; d 5,2 → 4,5 (1,00 → 1,16) | 0,95 s | pico suave |
| 4b Abelha | 18,6–19,6 | Abelha gigante com o ferrão na pele | az 12 → 2; el 24 → 25; d 4,6 → 4,0 (1,00 → 1,21) | 0,95 s | pico suave |
| 4c Baleia | 19,6–20,6 | Baleia salta ao lado do barquinho | az −8 → 1; el 11,5 → 10; d 7,6 → 6,8 (1,00 → 1,12) | 0,95 s | pico suave |
| 4d Armadura | 20,6–21,6 | A armadura vira a cabeça para o menino | az 12 → 3; el 16 → 17; d 5,3 → 4,6 (1,00 → 1,15) | 0,95 s | pico suave |
| 5 Chamada | 21,6–30,0 | Aponta para baixo, seta laranja desenhada, "QUER APRENDER A FAZER VÍDEOS ASSIM?" e "O LINK TÁ NA BIO" | az 10 → 2 → −6; el 15 → 17 → 19; d 5,0 → 4,3 → 3,95 (1,00 → 1,33) | 2,0 s até "link" + 3,6 s até o congelado | pico suave |

## Diferenças em relação ao brief
- Os tempos seguem a voz: o texto da chamada leva 7,2 s, então o beat 5 tem 8,4 s (pedido 5) e os beats 1 a 4 começam um pouco antes.
- Beat 4: quatro telas cheias de 1 s em corte seco, não uma tela dividida em quatro ao mesmo tempo.
- Beat 1: o celular gigante fica apoiado no chão, com a mão dele na borda.

## Conferência nos 900 quadros (antes dos quadros de teste)
Mãos: erro máximo 2,8 px em 540x960. Câmera dentro de algo: 0. Legenda sobre rosto: 0. Texto espelhado: 0 em 474 medidas. Sentado (barco): 0 cm de folga.
Altura da lente fora de 2,2–3,5 m: 0. Velocidade mínima entre picos: 16 % (limite 10 %).
Exceção registrada: 22 quadros com a personagem no ar (13,3–14,0 s), porque ela sai voando da janela, como pede o roteiro.
Herói do beat 3: 16,9 s, personagem com 41 % da altura.

## Prévia v1 (540x960), 02/01/2027
Corrigido na conferência: a árvore entrava na casa verde, as casas raspavam na janela de chat e a caixa SKILLS passava pela cabeça dele. Peças reposicionadas e arremesso refeito.
Teste novo `check/colisao09.ts` (peças que voam x peças, janela e pessoas): versão anterior com 6 pares em falha, atual com 0. Os demais testes foram repetidos nos 900 quadros e passaram.
Som: `relatorio-som.md`.

## Final (1080x1920), 02/01/2027
900 quadros, 30,000 s, h264 + aac (`entregas/ffprobe-final.txt`). Som: -14,1 LUFS, pico -3,4 dBFS. Piscada máxima 1,1 (limite 1,5), depois de desacelerar as asas da abelha.
Thumbs, todas do beat 3 e sem legenda: thumb-1 = 17,47 s; thumb-2 = 15,07 s (corte de 1,09x); thumb-3 = 16,47 s. NÃO POSTAR sem ok.

Final v2: mesma imagem, som novo sem borbulho de aquário nem estalinhos (`entregas/promo-skills_final_1080_v2.mp4`).

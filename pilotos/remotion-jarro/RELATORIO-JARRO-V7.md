# Jarro 15 s: correção v7 (física, escala real e fechamento), 27/12/2026

Mesma câmera (mesmas chaves, curvas, push-ins e deriva da v6) e mesmos beats. Só a cena de 15 s, sem vídeo completo.

## Entregas
- `out/jarro-v7-15s.mp4`: 1080x1920, 30 fps, yuv420p, h264 + aac, 15,0 s, 450 quadros (`out/jarro-v7-ffprobe.txt`)
- `out/jarro-v7-grade-2fps.jpg`: grade de 2 quadros por segundo
- `out/jarro-v7-prova-pes-no-chao.jpg`: prova de que os três pisam no chão, em 1 s, 5 s, 10 s e 14 s (recorte dos pés de cada um)
- `out/jarro-v7-quadro-5s-tres-no-chao.png`: quadro inteiro aos 5 s com os três no piso
- `out/jarro-v7-contato.txt` + `out/jarro-v7-contato-piso.jpg`: teste de contato (rodado antes do render), com as pegadas desenhadas sobre a imagem do palácio
- `out/jarro-v7-camera.txt`: teste de velocidade, cobertura, margem e cabeça
- `out/jarro-v7-tempo.txt`: render 112 s + encode 26 s

## Alturas assumidas (escala real)
A escala do palácio vinha de uma câmera da imagem a 3,3 m do chão, o que deixava o cenário uns 18 % grande. Medi os
objetos da própria imagem aprovada (`tools/v7/medir_escala.py`) e recalibrei a câmera da imagem para 2,8 m:

| item | v6 | v7 | alvo |
|---|---|---|---|
| personagem (Rafael, topo do cabelo) | 1,69 m | 1,69 m | ~1,70 m |
| Rival | 1,68–1,71 m | igual | ~1,70 m |
| Prefeito | 1,55–1,59 m | igual | (desenho do pacote mais baixo; ver abaixo) |
| jarro na mão do Rafael | 0,39 x 0,38 m | igual | jarro de mesa 0,30–0,45 m |
| jarro grande de chão do corredor | 1,02 m | **0,86 m** | até 0,90 m |
| jarrinho do corredor | 0,42 m | 0,36 m | 0,30–0,45 m |
| banco/aparador da esquerda | 0,58 m | **0,49 m** | assento 0,45 m |
| mesinha do braseiro | 0,81 m | **0,69 m** | mesa 0,75 m |
| degrau da escadaria do fundo | 0,20 m | 0,17 m | 0,15–0,18 m |
| pé-direito | 6,34 m | **5,38 m** | 4–6 m |
| arco do fundo | 7,0 m | 5,95 m | porta 2,10 m (arco monumental, maior) |

O corredor foi refeito nessa escala (`tools/v7/corredor.py` → `public/v7/corredor.json`). A câmera tem as mesmas chaves
da v6; o enquadramento do Rafael fica igual (41–56 % da altura). A diferença é que o fundo agora fica do tamanho certo.

## O que fechou
1. **Física, o Rival flutuando.** A causa era esta: o banco, os jarros e o bloco de pedra da esquerda são pintados na imagem e
   ficam no plano do chão. Quem fica atrás deles na profundidade aparece "em cima" deles. Fiz a máscara do **piso livre**
   (`tools/v7/piso_livre.py`: chão sem banco, jarro, braseiro, escada nem plataforma). O Rival e o Prefeito foram para o
   piso aberto do corredor: o Rival no tapete e o Prefeito no piso de pedra ao lado. Os três estão no mesmo plano do chão
   (y = 0), cada um com a pegada inteira sobre chão de verdade da imagem. Cada um tem uma sombra de contato nova, escura e
   justa sob os pés, além da sombra macia e da sombra projetada.
2. **Escala real.** Ver a tabela acima.
3. **Profundidade.** Testei os 450 quadros: quem está mais longe é sempre menor e tem o pé mais alto na tela (900/900 pares PASS).
   Os pés do Rival e do Prefeito ficam sempre visíveis acima da cabeça do Rafael (folga mínima de 2,2 % da tela).
4. **Contato.** `tools/v7/check_contato.py` roda antes do render e deu PASS. Ele confere:
   - pé no plano do chão;
   - pegada no piso livre;
   - ninguém atravessa ninguém (distâncias de 1,25 a 8,5 m);
   - profundidade;
   - jarro do tamanho da mão.

   A mão continua no desenho aprovado: o jarro é parte do desenho do corpo, então a mão encosta nele por construção.
5. **Restos da v6:**
   - **Faixa de piso esticada à direita do tapete:** refeita com o piso do próprio palácio na mesma profundidade, copiado
     1,5 m ao lado. Mesma escala e mesmas juntas em perspectiva, sem esticar (`tools/v7/tapete.py`).
   - **Tronco estreito nos desenhos novos:** os corpos da folha v6 eram 17 % mais estreitos que os da v5. Alarguei 12 % na
     horizontal. O tronco fica a cerca de 7 % do v5 e o jarro achata só 7 %, o que ainda lê como o mesmo jarro (0,38 m de largura).

## Testes
- Velocidade da câmera: vale/pico 0,218 PASS (mínimo 0,10); janela de 1 s mais lenta 0,160 m/s PASS.
- Cobertura: 0 px fora da imagem aprovada PASS.
- Margem de 8 %: Rafael, Rival e Prefeito PASS. Ninguém escondido atrás do Rafael PASS.
- Contato: PASS em todos os itens (`out/jarro-v7-contato.txt`).

## O que ainda fica (honesto)
- **Prefeito:** mede 1,55–1,59 m porque o desenho do pacote é mais baixo, com o mesmo tamanho de rosto do elenco.
  Deixei como desenhado. Se o Bruno quiser os três a 1,70 m, é só um fator de escala (o rosto dele cresce cerca de 8 %).
- **Rival e Prefeito mais ao fundo:** ficaram mais longe que na v6, porque o piso livre e a regra "pé visível acima da
  cabeça do Rafael" pedem isso. Cada um ocupa 15–18 % da altura do quadro (na v6 eram 17–22 %).
- **Mão no jarro:** é o desenho do pacote. Não há mão separada para conferir pixel a pixel.

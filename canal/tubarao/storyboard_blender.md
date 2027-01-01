# Storyboard Blender — Tubarão (estilo abelha: macro + corte por dentro)

**Duração:** narração 32,28 s + 0,7 s de cauda = **33,0 s (990 quadros a 30 fps)**. Blender 5.2.6 LTS, Cycles.
**Mundos:** EXTERIOR (debaixo d'água, macro da boca do tubarão na canela) e CORTE (corte transversal da perna). A câmera **viaja**: entra no corte com um push-in contínuo (dissolve de 0,4 s mascarado pelo movimento) e sai do mesmo jeito. **2 transições em 33 s, zero corte seco.**
**Rótulos:** nenhum. **Número exato:** nenhum. **Legendas:** 1–2 palavras por vez, faixa inferior segura (y ≈ 1460/1920); em cada cena, conferir que a legenda não cobre o dente nem a perna em foco (cena 4 e 6: legenda sobe/desce conforme o herói).

## Elenco e materiais (Seção 14)
| Peça | Modelo e material | Cor fixa no vídeo inteiro |
|---|---|---|
| Tubarão-branco (só cabeça e parte do corpo em macro) | Modelado no Blender: focinho com poros (ampolas de Lorenzini), fendas branquiais, olho preto com reflexo, gengiva rosada úmida; pele com dentículos (bump fino), dorso cinza-azulado e ventre branco com a linha de contraste real | dorso cinza-azulado, ventre branco |
| Dente serrilhado | Triangular, achatado, serrilha modelada na borda (não textura); esmalte translúcido (subsurface + coat), raiz mais opaca | marfim/branco |
| Perna (canela/panturrilha) | Pele com poros, pelinhos finos, SSS; no corte: epiderme fina, derme rosada, **gordura amarela** em lóbulos, **músculo vermelho com fibras**, tíbia e fíbula **marfim porosas**, artéria com parede translúcida e sangue dentro, nervo amarelado | pele natural; gordura amarela; músculo vermelho; osso marfim |
| Sangue | Na ferida: vermelho vivo com brilho úmido. Na água: nuvem de partículas + filetes (rastro) que sobem e se espalham, nunca sólido | vermelho vivo |
| Água | Azul-esverdeada clara, raios de sol (volumétrico leve), cáusticas no fundo desfocado, partículas em suspensão | — |

## Cenas (palavra por palavra, tempos da narração aprovada)

| # | Tempo | Narração (início de cada palavra-chave) | Mundo | Câmera | Ação / física | Luz |
|---|---|---|---|---|---|---|
| 1 **GANCHO** | 0,00–4,60 | "Isso é o que acontece quando um tubarão[1,59] te morde[2,27]... e você sobrevive[3,67]." | EXT | Macro lateral na altura da boca, lente 50 mm, push-in lento + leve drift; foco travado nos dentes | A boca **já está fechando** na canela no quadro 1: antecipação (mandíbula abre um pouco mais e projeta) → fecha com aceleração. A pele **afunda em covinhas** sob cada dente antes de furar (≈0,3 s), depois os dentes entram; primeiros fios de sangue saem e sobem na água em partículas | Sol de cima atravessando a água (raios suaves), rim light frio no tubarão, fill azul claro; fundo desfocado claro |
| 2 **VIRADA** | 4,60–7,90 | "Mas[4,76], na maioria das vezes, ele nem queria[6,82] você." | EXT | Drift ao longo do focinho até o olho, sem corte | O olho do tubarão gira para trás no momento da mordida (comportamento real do tubarão-branco); o corpo dá um pequeno tranco de cabeça; sangue continua subindo | Igual à cena 1 |
| 3 | 7,90–10,70 | "Os dentes[8,17] têm serrinha[8,79], como faca[9,71] de pão." | EXT | Macro extremo deslizando pela borda de um dente da fileira da frente até o ponto onde ele entra na pele | Serrilha em contraluz; a pele em volta do dente está esticada e afundada (contato real, sem atravessar) | Contraluz forte no dente (rim) para ler a serrilha |
| 4 | 10,70–14,60 | "Eles atravessam[11,03] a pele[11,79], a gordura[12,48] e chegam no músculo[13,97]." | EXT→**CORTE** | Push-in contínuo para dentro: a câmera passa pela face do corte transversal (dissolve 0,4 s em 10,7–11,1). Depois, enquadramento frontal do corte, descendo junto com a ponta do dente | Corte transversal da perna: os dentes (de cima e de baixo) descem camada por camada **sincronizados com as palavras**: pele[11,79] cede e abre, gordura[12,48] se afasta em volta do dente, músculo[13,97] é alcançado. As camadas se deformam em volta do dente (o tecido abre ao redor, nada some) | Luz própria dentro do corte (área suave na frente), fundo água clara atrás da perna |
| 5 | 14,60–18,60 | "Aí ele percebe[15,22] que você não é a presa[16,64] dele... e solta[17,97]." | CORTE | Recuo suave para mostrar o corte inteiro + a mandíbula atrás do plano | A mandíbula para, hesita (pequena pausa) e **abre** em "solta": os dentes saem pelo mesmo caminho por onde entraram, puxando sangue; o tecido volta parcialmente (elasticidade) e ficam os furos; **um dente quebra na raiz e fica**. O sangue sai dos furos para a água em partículas e filetes que sobem | Igual à 4 |
| 6 **MAIS ESCURA** | 18,60–23,60 | "O perigo agora é o sangue[19,76]: se uma artéria[20,94] rasga[21,44], cada segundo[22,48] conta." | CORTE | Push-in no músculo da panturrilha até a artéria (caminho aberto pela ferida, sem atravessar tecido) | A artéria com a parede rasgada: o sangue sai **em pulsos** no ritmo do coração (~1,2 Hz), enche a ferida e escorre para a água; a nuvem vermelha cresce | Cena mais escura (muito vermelho + nuvem de sangue): fill extra quente-neutro e rim claro na artéria; testar a 50% de brilho |
| 7 | 23,60–26,70 | "E às vezes um dente[24,58] fica cravado[25,11] lá dentro[25,85]." | CORTE | Pan suave até o dente que ficou, push-in no esmalte | O dente quebrado está cravado no músculo, com o tecido apertado em volta (contato sem folga e sem atravessar); reflexo do esmalte; uma gota de sangue escorre pela raiz | Rim light no dente |
| 8 **PAYOFF** | 26,70–33,00 | "Ele nem sente falta[27,63]: atrás[28,55], outro dente[29,77] já está pronto[30,58] para tomar o lugar[31,15–31,63]." | CORTE→**EXT** | Recuo para fora do corte (dissolve 0,4 s em 26,7–27,1) e câmera acompanha o tubarão se afastando; então "raio-X" da mandíbula: a gengiva fica translúcida mostrando as fileiras de trás | O tubarão nada para longe com ondulação de corpo e cauda (sem velocidade constante). Na mandíbula, o buraco do dente perdido; em "tomar o lugar" o dente da fileira de trás **gira para a frente e ocupa o buraco** (como uma esteira). Termina na fileira de dentes completa: fecha o loop com a primeira imagem | Sol de cima, fundo claro; gengiva translúcida com luz interna |

## Câmera e física (checagem antes do render)
- Câmera sempre em água livre ou na frente da face do corte: **nunca dentro** de tubarão, perna, dente ou osso. `tools/check_contact.py` mede câmera×geometria em todos os quadros.
- Dente×pele×gordura×músculo: o tecido deforma em volta do dente (campo de deslocamento ligado à posição de cada dente); a pele afunda antes de abrir. Medir penetração sem caminho (dente dentro de tecido não-aberto) = 0 mm em todos os quadros.
- Mandíbula×perna fora do corte: os dentes nunca atravessam a pele sem a covinha/abertura correspondente.
- Sangue: partículas com flutuação + difusão + arrasto da água; nada aparece e some no mesmo quadro.
- Tubarão: ondulação do corpo/cauda com easing (arranque com antecipação, nado sem velocidade constante).

## Quadros de teste (antes de animar os trechos)
1. **T1 — tubarão** (cena 1/2): cabeça em macro na canela, pele afundando sob os dentes.
2. **T2 — dente serrilhado** (cena 3): macro da serrilha em contraluz.
3. **T3 — perna em corte** (cena 4): pele, gordura, músculo, osso em camadas, dente descendo.
4. **T4 — mais escura** (cena 6): artéria rasgada com sangue na água.
Cada quadro conferido com brilho a 50% (quase-preto < 11%).

## Som (por passo, nenhum efeito repetido igual)
Ambiente submarino abafado contínuo; 0,3 s estalo grave da mordida + rangido de pressão; 4,7 s tranco de cabeça/bolhas; 8,2 s raspado fino serrilhado; 11,8 / 12,5 / 14,0 s três rasgos úmidos diferentes (pele, gordura, músculo); 17,9 s mandíbula soltando + estalo do dente quebrando; 15–18 s giro de cauda; 18,8–23,6 s pulso grave do coração (cada batida variada); 25,1 s "tic" do dente cravado; 31,2 s clique da fileira girando. Música mínima, bem abaixo da voz; voz −14 LUFS.

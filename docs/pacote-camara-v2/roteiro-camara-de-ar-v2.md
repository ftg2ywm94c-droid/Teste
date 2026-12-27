# Vídeo completo novo — Câmara de ar (v2, auditoria de física/lógica 27/12)

## O que a v1 tinha de errado (antes de mandar pro Claude)
1. "Mil reais por hora" num teste de 4 minutos — conta não fecha. Agora: mil reais se ficar os 4 minutos.
2. Ouvido estalando sem causa: ouvido estala quando a pressão SOBE (avião descendo). Na v1 o ar só acabava. Agora o ventilador continua empurrando ar pra dentro com a saída fechada: a pressão sobe, o ouvido estala, o ponteiro entra no vermelho e a porta fica presa pela pressão — cada efeito tem causa visível.
3. Cadeira tremendo sem causa — cortada. Quem treme é o cano/ponteiro com a pressão.
4. Válvula "plantada desde o início" só existia no beat, não na narração nem na tela. Agora ela é plantada na narração e na imagem por volta dos 13s, vermelha, atrás do painel, e paga no clímax com a analogia da panela de pressão — que agora é literal: é pressão mesmo.
5. Porta fechando atrás do Rival sem mecanismo. Agora ele pisa no sensor do chão (visível desde o primeiro beat dentro da câmara) e o ciclo recomeça sozinho. Loop com causa.
6. Cenário único parado, contra a regra de 27/12 (cenário vivo, nunca fixo). Agora são 4 ambientes e o mundo se move em todo beat.

## Título
Ele fechou a porta e o ar acabou 😱

## Narração (163 palavras ≈ 57,4s a 2,84 palavras/s, voz Luciano)
"Se você fechar essa porta, o ar acaba em quatro minutos. Você vê:
atrás dela fica a câmara de testes do laboratório, e quem ficar
sentado lá dentro ganha mil reais. Rafael aceitou na hora. O Rival
riu e disse que era dinheiro fácil. Ele reparou numa válvula
vermelha atrás do painel, mas não deu importância. Mas quando a
porta travou, o ventilador continuou empurrando ar para dentro, e a
saída estava fechada. Primeiro o vidro embaçou. Depois o ouvido
dele estalou, igual quando o avião desce. O Rival bateu no vidro e
mandou ele relaxar. Só que o ponteiro entrou no vermelho e a porta
não abria, presa pela pressão. Rafael lembrou da válvula atrás do
painel, igual tampa de panela de pressão. Ele girou a válvula, o ar
escapou de uma vez e a porta abriu sozinha. O Rival entrou correndo
para pegar o dinheiro, pisou no sensor do chão, a porta fechou
atrás dele. E o relógio recomeçou do zero."

## Beats (cenário + o que se move no mundo + câmera)
0-4 EXTERIOR do laboratório: Rafael grande na porta da câmara,
  consequência na tela, empilhadeira passa ao fundo, push-in.
  Rival deboche. Porta redonda com vidro, relógio em 4:00.
4-13 CORREDOR -> DENTRO: câmera viaja atrás do Rafael entrando,
  porta desliza e trava. Cadeira, sensor do chão visível, painel
  com válvula vermelha plantada (close rápido sem parar a câmera),
  Rival ri do lado de fora do vidro.
13-25 DENTRO: ventilador girando empurrando ar, saída fechada com
  grade; vidro embaçando aos poucos, ouvido estala (mão na orelha),
  canos vibrando. Rival bate no vidro.
25-38 CLOSE painel/ponteiro: ponteiro subindo pro vermelho, luz
  vermelha, Rafael empurra a porta e ela não cede (pressão),
  papelada no chão tremendo com o ar.
38-50 CLOSE válvula: mão gira a válvula, jato de ar escapa,
  névoa sai, ponteiro cai, vidro desembaça.
50-58 EXTERIOR: porta abre sozinha, Rafael sai, Rival corre pra
  dentro pelo dinheiro, pisa no sensor, porta fecha, relógio
  volta a 4:00 e começa a contar. Loop no gancho. Sem moral, sem CTA.

## Física/escala (regra de 27/12, sem exceção)
Personagem 1,70m, porta 2,10m, pé no chão com sombra de contato,
sensor é placa no piso (não pedestal), válvula na altura da mão
(~1,2m), painel e relógio legíveis, nada flutua, mão toca a válvula
de verdade (check_contact antes do render).
Cenários são do Claude, biblioteca modular reutilizável (corredor,
câmara, painel, exterior), textura CC0, nível referência — não
depende de imagem gerada pelo Muse.
Sem aprovação de Bruno nos quadros de teste, sem render completo.

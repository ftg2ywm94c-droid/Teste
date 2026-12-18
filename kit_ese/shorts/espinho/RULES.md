# Espinho no volante — calibração (NÃO POSTAR)

Regras do Bruno para este short. Cada uma vira teste em `checks.ts` quando dá para medir.

1. Só a skill cartoon-shorts-kit; nada do pipeline antigo. Personagem = o do kit (`buildCharacter`), sem método próprio.
2. Cenário e objetos modelados no Blender (GLB carregado na cena do kit), realistas como a referência.
3. Personagem na proporção da referência: cabeça 45 % da altura, corpo 25 %, pernas 30 %; sem nariz, sem orelha; sorriso com dente em grade; roupa em bloco de cor com no máximo 3 detalhes de profissão; cabeça branca chapada, sem sombra nem brilho. → teste: L* da cabeça 96-99 em recorte 1080.
4. Cidade saturada, céu azul vivo, reflexo em lataria e vidro, sombra longa; 2-3 textos legíveis em português por cenário; multidão sem figurante repetido.
5. Narração em português, 55-65 s (Luciano, ElevenLabs eleven_v3), sem acelerar a voz: se passar, corta texto. `voice_prep.py` sempre com `--speed 1.0`.
6. Legenda de 1-2 palavras na faixa segura, nunca sobre rosto ou corpo.
7. Verificadores de contato e câmera com PASS antes de qualquer prévia.
8. Linha do tempo de 60 s do Bruno (0-4 rodovia e batida; 5-7 voo até o prédio verde; 8-11 chefe nas placas; 12-17 táxi; 18-24 noite e espinho; 25-29 escritório e multidão; 30-39 placar 0→1→15→30; 40-44 airbag e óculos; 45-53 cidade devagar; 54-60 celular e fim sem CTA).
9. Sem CTA, sem A/B, sem moral. Selo `HISTÓRIA DE FICÇÃO`. Nenhum render final sem aprovação do Bruno.
10. Entrega: 1080x1920 30 fps com ffprobe; quadros dos segundos 8, 20, 35 e 55 lado a lado com a referência (folhas fora do repositório público).
11. (Bruno, 18/12) Câmera e espaçamento medidos na referência (`medicao_referencia.md`): plano lento de 1-2 s com aproximação lenta, ligado ao próximo por viagem rápida de ~0,7 s; só ~6 cortes secos. No quadro dos 8,5 s: lente 43°, câmera a 1,24 m, chefe a 4,9 m, poste 1,5 m à esquerda dele. Teste em `checks.ts`: lente do plano do chefe entre 40° e 47° e câmera entre 1,1 e 1,4 m.
12. (Bruno, 18/12) "Repasse cada medida da referência para o nosso vídeo, deixando iguais": a câmera segue os 71 trechos medidos na referência (`ritmo_referencia.json`), com a mesma duração e o mesmo movimento (fluxo da imagem em px por quadro; aproximação em ‰ por quadro). Cortes secos só onde a referência corta (6). Troca de lugar = dissolve, como na referência. Teste: `checks.ts`, REGRA 12 (lento: diferença ≤ máx(1,5 px; 50 %); viagem: 0,4-2,5 vezes).
13. (Bruno, 18/12) Cenários e objetos de cada plano desenhados no Blender 5.2, com texturas PBR 2k (Poly Haven, CC0) baixadas por `blender/baixar_texturas.py`.
14. (Bruno, 18/12) Corpo 100 % no lugar certo, a mesma lógica do teste da mulher do avião: a silhueta inteira de cada personagem (tronco, cabeça, quepe, braços, mãos, pernas, pés), quadro a quadro, dentro da cabine do carro (portas, teto, para-brisa, painel, console, encosto, aro do volante) e a ≥ 3 cm do espinho; em pé, sem atravessar paredes (lojas, Secretaria, escritório) nem móveis. Teste: `checks.ts`, REGRA 14. O espinho foi encurtado (ponta a 23 cm do cubo) para ter 3 cm de ar até o peito.

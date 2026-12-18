# CLAUDE.md — E se? (@Eselab.3D)

> 4ª versão, 18/12/2026, por decisão do Bruno: a produção usa SOMENTE a skill cartoon-shorts-kit
> (https://github.com/WinkLore/cartoon-shorts-kit). A base anterior (CLAUDE.md até 18/12/2026, ESTILO, regras de física
> e detalhe, guia do canal, playbook) está arquivada, sem nada apagado, em `projeto_videos3d/arquivo_base_2026-12-18/`.
> Este arquivo guarda só as REGRAS DO CANAL. Todo o MÉTODO de produção (personagem, cenário, câmera, física, qualidade
> visual, verificadores) é o da skill: `SKILL.md`, `references/` e `checkers/` da cópia de trabalho do kit. Não misturar os dois métodos.

## 1. Método de produção = a skill
- Seguir o fluxo do `SKILL.md` do kit, com as 4 paradas com o Bruno (ideia, roteiro + voz, quadro do cenário, entrega).
- Verificadores da skill em toda cena (contato e câmera com PASS) antes de qualquer prévia, e revisor separado.
- Regras pedidas pelo Bruno viram itens numerados no `RULES.md` do short e, quando der, teste no `checks.ts`.

## 2. Regras do canal por cima da skill (vencem o kit quando conflitarem)
- **Formato Rick Clips, sem A/B:** gancho absurdo nos 3 primeiros segundos; protagonista desacreditado, plateia rindo pelo menos 2 vezes e provado certo no final; escalada em 3 tempos; a última frase é a imagem final, sem moral, sem CTA e sem "comenta A ou B".
- **Narração:** português, 55-65 s. Se passar, corta texto (com aprovação do Bruno), nunca acelera a voz. Voz: ElevenLabs `eleven_v3`, voz Luciano, `pt`.
- **Legenda:** 1-2 palavras por vez, na faixa segura inferior, nunca sobre rosto ou corpo.
- **Personagem (proporção da referência):** cabeça 45 % da altura, corpo 25 %, pernas 30 %; cara mínima sem nariz e sem orelha; boca larga com dente em grade no sorriso; roupa em bloco de cor com no máximo 3 detalhes de profissão; cabeça branca chapada, sem sombra nem brilho. Feito com o personagem da skill.
- **Cenário de cidade:** saturado, céu azul vivo, reflexo em lataria e vidro, sombra longa; 2-3 textos legíveis em português por cenário; multidão sem figurante repetido.
- **Título:** 5 a 7 palavras, sem emoji, objeto concreto + consequência impossível (a aposta).
- **Hashtags fixas:** #Ese #HistoriasDeSuspense #Suspense3D + 1-2 do tema. Nunca #viral/#fyp sozinhas, nunca #Shorts no título. TikTok e Instagram: no máximo 5; Facebook: 2-3.
- **Selo:** ficção = `HISTÓRIA DE FICÇÃO`; fato real verificado = `HISTÓRIA DE FICÇÃO • FATOS REAIS`. Uma vez, no topo.
- **Horários de postagem (America/Sao_Paulo), seg/qua/sex:** 13h YouTube · 18h Instagram · 20h TikTok + Facebook. Metricool sempre em America/Sao_Paulo e sem selo de IA.
- **Aprovação:** nenhum render final sem aprovação explícita do Bruno.
- **Entrega:** 1080x1920, 30 fps, sem bordas, com ffprobe (largura, altura, duração, fps) e sha256; cópia em `projeto_videos3d/entregas/`. Nunca dizer 1080 nativo quando for ampliação.
- **Calibrações** são privadas: arquivadas e marcadas NÃO POSTAR.

## 3. Trabalho
- Toda mensagem para o Bruno em português.
- Não inventar fatos. Não destruir o que funciona: arquivar em vez de apagar e registrar mudanças em `projeto_videos3d/CHANGELOG.md`.
- O repositório é público: nunca versionar quadros do vídeo de referência nem folhas que os contenham.

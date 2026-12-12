# V29 "Seu motorista chegou" (canal E se?, português; ficção pura + Você decide): registro e limitações

## Entrega
- `v2/ep29/out/29_seu_motorista_chegou_1080x1920.mp4` (não vai para o git): 62,1 s, 1864 quadros, render nativo 1080x1920 (Remotion + three.js, `teste_xavier/src/videos/corrida/`), 30 fps.
- Narração: `narracao/29_narracao.mp3` (ElevenLabs eleven_v3, pt, sem mudar a velocidade; 188 palavras; pausas inseridas como silêncio). A versão antiga de 51 s ficou em `narracao/29_vozes/29_narracao_v0_51s.mp3`.
- Roteiro: `roteiros/29_corrida_v2.md` (ficção pura: selo só `HISTÓRIA DE FICÇÃO`, uma vez, no topo, 0,25–3,4 s). Nenhum nome falado ("Marcos" só aparece escrito na tela do celular).
- Efeitos: 13 SFX ElevenLabs novos (`assets/sfx_ia/gerar_29.py`, créditos em `assets/sfx_ia/CREDITOS.md`); som em `v2/ep29/audio.py` + `tensao_cfg.py`.
- Capa: `thumbnails/29_seu_motorista_chegou_capa.jpg` (quadro 1709, o prata pisca do outro lado da rua; "ERA O SEU?"), `v2/ep29/capa.py`.
- Publicação: `v2/ep29/publicacao.md` (texto do usuário; título ajustado para ≤60 caracteres).

## Teste de luz (aprovado pelo usuário)
- Brilho 50% (`brilho50.py`): casa 47/30% e 51/32%, acelera 54/37%, travas na versão natural (média 41, quase preto 44%) com o brilho azul pela metade; celular +20%; forro azul-roxo escuro `#2a2738` e fill 1,3 dentro do carro.

## Câmera
- 16 cortes secos (`CUTS29`), cada trecho com a própria spline; o limitador de giro e a suavização reiniciam nos cortes. Isso substituiu os giros de 180° da câmera contínua, que deixavam quadros pretos/borrados.
- O velocímetro da cena 5 virou um plano externo (o carro passando pelas casas): por dentro ele ficava preto.

## QC e pente fino (2026-12-05)
- `v2/ep29/out/qc_report.json`: aprovado em todas as checagens (62,1 s, h264 1080x1920 30 fps, AAC 48 kHz, −14,2 LUFS, pico −1,6 dBTP, narração alinhada 0 ms / correlação 0,92, sem preto, sem congelamento).
- Pente fino §13 nos lotes brutos (1 quadro a cada 10) achou 2 defeitos, corrigidos e re-renderizados só nos trechos afetados (`teste_xavier/scripts/rerender_corrida.sh`):
  - 8,7–9,7 s: sua cabeça (de perfil, desfocada) tapava meia tela; câmera passou para o vão entre os bancos (`f29.bak_prepf1.ts` guarda a anterior).
  - 27,1–27,5 s: a câmera começava na frente da sua cabeça e olhava através dela; foi para o banco vazio ao lado (`f29.bak_prepf2.ts`).
- Pente fino no MP4 achou legendas brancas ilegíveis sobre fundo muito claro; corrigido só na legenda (sem novo render):
  - `LEG_MV`: subidas para o céu escuro em 27,1–30,4 s (faróis do prata), 34,3–36,2 s (asfalto) e 43,0–46,9 s (posto).
  - `LEG_FX` (opção nova e opcional em `v2/captions.py`): contorno grosso + sombra em 43,0–52,9 s (chão branco do posto, "Desce").

## Limitações conhecidas (aceitas)
- 46,9–47,5 s: a câmera passa por cima do carro entrando no posto; pelos vidros escuros dá para ver a cabeça do motorista. Um corte seco foi testado e não melhorou; ficou o plano original.
- 54,0–54,4 s: a câmera passa rente à porta aberta (painel cinza liso) antes do seu rosto assustado.
- 28–30 s: o capô do prata reflete a luz e parece estourado, embora o farol esteja "apagado" na narração (plano "prata colado" aprovado assim).
- Legendas: 85 blocos de 1–2 palavras; alguns têm 3–4 palavras curtas (ex.: "COM UMA VIATURA.", "E A SUA RUA.") pela regra de não terminar em artigo.

# V28 "A piscina embaixo do reator" (canal E se?, português; Você decide + fato real): registro e limitações

## Entrega
- `v2/ep28/out/28_1080x1920.mp4` (não vai para o git): 59,5 s, 1785 quadros, render nativo 1080x1920 (Remotion + three.js, skill Xavier; quadros conferidos em 1080x1920), 30 fps.
- Narração: `narracao/28_narracao.mp3` (Luciano, ElevenLabs eleven_v3, pt, sem mudar a velocidade).
- Fatos: `roteiros/28_chernobyl.md` ("Fatos verificados", com fontes). Ficção: rostos, gestos, o "você" e o ambiente desenhado. A data exata não é citada (as fontes divergem), só "maio de 1986".
- Efeitos: 8 SFX ElevenLabs (`assets/sfx_ia/gerar_28.py`, créditos em `assets/sfx_ia/CREDITOS.md`).
- Mundo: `teste_xavier/src/videos/cherno/` (usina em chamas, sala de controle, escada, porão alagado com canos e válvulas). Câmera única do quadro 0 ao fim (`f28.ts`, versão anterior `f28_v2.ts`); o loop fecha no reator em chamas.
- Visual §14: usina do Blender (`blender/usina28.py`), PBR com HDRI e texturas de foto. Só os personagens continuam desenhados.

## Créditos de cenário (Poly Haven, CC0)
- Texturas: concrete_wall_008, concrete_floor_worn_001, rusty_metal_02, painted_concrete, concrete_wall_004, metal_plate, rough_concrete, asphalt_02, corrugated_iron_02, rust_coarse_01.
- HDRIs: moonless_golf, dikhololo_night, qwantani_night_puresky.

## QC e pente fino (2026-12-04)
- `v2/ep28/out/qc_report.json`: aprovado em todas as checagens.
  - 59,5 s, h264 1080x1920 30 fps, AAC 48 kHz;
  - −14,4 LUFS, pico −1,7 dBTP;
  - narração alinhada (atraso 0 ms, correlação 0,98);
  - sem preto e sem congelamento.
- Simulação da câmera (`sim28`): nenhum giro acima de 4°/quadro, nenhuma posição ruim.
- Pente fino §13 (1 quadro a cada 10, 179 quadros por passada, folhas de 30):
  - antes do render (pf1–pf4);
  - nos lotes brutos conforme ficavam prontos;
  - três vezes no MP4 final.
- Achados antes do render, já corrigidos:
  - asfalto vazio em 57,7–58,7 s;
  - parede da escada tapando você em 13,4–13,7 s;
  - colega cortado na borda em 23,7–24,1 s.
- Achados no MP4 final, corrigidos só na legenda (sem novo render):
  - a legenda no meio da tela (y ≈ 1000) cobria o rosto na maior parte do vídeo. Agora fica em y ≈ 1190–1280, abaixo do rosto, e sobe para cima da cabeça nos closes (15–16,5 s, 26,6–37 s com os cartões A/B e os nomes, 40,2–42,7 s e 44,3 s);
  - a legenda "COMENTA A OU B" duplicava o cartão final e foi tirada nesse trecho (`LEG_HIDE`, novo e opcional em `v2/captions.py`).
  - Configuração anterior guardada em `v2/ep28/captions_cfg_v1.py`.
- Capa: quadro 40 do vídeo (reator em chamas), com "CHERNOBYL / A PISCINA EMBAIXO DO REATOR / VOCÊ DESCERIA?". O quadro 870 (a escolha) foi testado e descartado: metade de cima preta e nada de Chernobyl na imagem.

## Limitações conhecidas
- Aos 45 s (quadro 1350), a passagem de bastão da água do porão para você na escada deixa você na borda do quadro por alguns quadros.
- A voz diz "lá embaixo" e o Whisper ouviu "aí embaixo"; a legenda mostra "LÁ", que é o texto enviado à voz.
- Os colegas são o mesmo desenho com pequenas variações (óculos, bigode); os nomes aparecem nos cartões.

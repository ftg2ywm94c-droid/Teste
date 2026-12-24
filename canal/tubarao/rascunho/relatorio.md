# Tubarão — rascunho 540x960 (aprovação nº 4)

## ffprobe
width=540 · height=960 · r_frame_rate=30/1 · nb_frames=990 · duration=33.000000

## Contato (tools/check_contact.py, a cada 6 quadros, 165 quadros medidos)
- 1ª passada: FALHOU em 15,2–17,6 s — gengiva inferior até 4,3 mm dentro da perna (e mandíbula 1,2 mm) com a boca toda fechada.
- Correção: profundidade máxima dos dentes de baixo 3,30 → 2,72 cm (ainda chegam no músculo). Trecho 430–990 renderizado de novo.
- 2ª passada (quadros 432–560): **PASSOU** — perna×gengiva 0,0 mm, perna×mandíbula 0,0 mm, dentes só dentro de tecido com caminho aberto.
- Câmera: nunca dentro de geometria (mínimo 9,3 mm da pele, em 11,0 s).
- O trecho 774–812 foi re-renderizado depois só com mudança de sangue/luz (sem mudar geometria).

## Brilho a 50% (um quadro a cada 3)
- Pior quadro: 9,5% de pixels quase pretos (limite ~11%). Média 1,8%. Brilho médio 51/255.
- Cenas 6–7 (nuvem de sangue): sombras levantadas na montagem + luz de preenchimento na nuvem e nuvem mais fina a partir de 25,8 s.

## Som
- Mix final: −14,3 LUFS integrado, pico −1,5 dBTP. Lista de efeitos com tempos: `som/loudness.md`.

## Arquivos
- `previa_tubarao_540x960.mp4`, `contact_sheet_segundos.jpg`, `zoom_contatos.jpg`, relatórios de contato, `brilho50.txt`.

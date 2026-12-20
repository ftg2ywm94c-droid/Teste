# Perdeu a perna e voltou aos tubarões — rascunho 540x960 (NÃO POSTAR)

Arquivo: `out/rascunho.mp4` · folha: `out/sheet.jpg` · contatos: `out/quadros-teste-contato.jpg` · efeitos: `out/efeitos.md`

## ffprobe
- vídeo h264 540x960, 30 fps, 1806 quadros; áudio AAC 48 kHz estéreo; 60,2 s

## Som (medido no mp4 final)
- -14,1 LUFS integrado, LRA 2,4 LU, pico verdadeiro -1,9 dBTP
- voz -14,1 LUFS; música 25 LU abaixo da voz, muda no ataque (7,3-10,8 s); 26 efeitos (efeitos.md)

## Checks da engine (com o vídeo) — PASS
- cabeça 1,042 (todos); contorno +418 a +477 %
- câmera: 7 tomadas PASS (tranco isolado ≤ 2,7 %, rotação isolada ≤ 0,01°)
- pés: 0,00012 px de deslize

## Testes extras (Claude)
- contato no filme inteiro (602 quadros): PASS, 0 falhas; pior contato 0,026 (pé na água, 27,9 s); câmera ≥ 0,62 m de qualquer superfície
  - coberturas declaradas (não são atravessamento): pernas/quadril sob o cobertor (rafa_cama) e nadadores dentro da água (191)
  - tubarão × corpo: zero contato; a espuma cobre o corpo antes do "arrancou" (7,45-7,8 s)
- câmera/cabeça/pés em geometria (check_clipping): PASS
- legenda sobre corpo: 5 quadros marcados, todos em 21,3-21,7 s (hospital). Falso positivo conferido no quadro:
  a legenda fica sobre a cama e o piso; o teste conta as pernas que estão sob o cobertor.

## Cortes e viagens
- 6 cortes secos: 3,15 (lembrança dos 19 anos) · 22,12 (zombador) · 23,92 ("Mas Rafael") · 28,07 · 34,35 · 50,41
- viagem contínua: mar → praia → subida → janela da clínica; zombador → mar aberto; mesa da mangueira → barbatanas; onda → final

## Pontos fracos que eu vejo
- quadros de viagem sem personagem: 9-10 s, 30 s, 37 s, 46 s, 54 s (só água/areia por ~1 s cada)
- 47-48 s: Rafael pequeno no quadro entre as barbatanas

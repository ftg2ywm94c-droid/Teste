#!/bin/bash
# Comparativo lado a lado: referência (esquerda) x render (direita), um par por personagem/close.
# uso: tools/comparativo.sh <dir_render> <saida.jpg>
# Recortes das células na folha de referência (out/ref/elenco-referencia.jpg, 1820x1125).
R=out/ref/elenco-referencia.jpg; D=$1; O=$2; T=$(mktemp -d)
# ordem do Elenco.tsx: 0 Rafael 1 Rival 2 Prefeito 3 Bruno 4 Dono 5 Hospede 6 Hospede2 7 Motorista 8 Cachorro, 9-16 closes Rafael
REFS=( "0:225:150:420:#ref Rafael (usa célula 3 confiante como 'em pé')"
  "930:225:150:420" "1150:225:150:420" "1370:225:150:420" "1590:225:150:420"
  "930:220:600:440" "1150:220:600:440" "1370:220:600:440" "1590:220:600:440"
  "0:225:150:420" "225:225:150:420" "450:225:150:420" "675:225:150:420"
  "0:225:610:420" "225:225:610:420" "450:225:610:420" "675:225:610:420" )
REFS[0]="450:225:150:420"
i=0; L=""
for r in "${REFS[@]}"; do
  IFS=: read x w y h _ <<< "$r"
  n=$(printf %02d $i)
  ffmpeg -v error -y -i $R -vf "crop=$w:$h:$x:$y,scale=-1:600,pad=330:600:(ow-iw)/2:0:0xf6f1ea" $T/r$n.png
  ffmpeg -v error -y -i $D/element-$n.png -vf "scale=-1:600,crop=330:600:(iw-330)/2:0" $T/o$n.png
  ffmpeg -v error -y -i $T/r$n.png -i $T/o$n.png -filter_complex "[0][1]hstack,pad=680:620:10:10:0x999999" $T/p$n.png
  i=$((i+1))
done
ffmpeg -v error -y -i $T/p%02d.png -start_number 0 -vf "tile=6x3:color=0x999999" -frames:v 1 -q:v 3 $O
rm -rf $T

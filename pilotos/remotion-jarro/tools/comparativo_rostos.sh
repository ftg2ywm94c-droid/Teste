#!/bin/bash
# Close dos rostos: 8 expressões do Rafael, referência (esquerda) x render (direita), mesma escala de cabeça.
# uso: tools/comparativo_rostos.sh <dir_render> <saida.jpg>
R=out/ref/elenco-referencia.jpg; D=$1; O=$2; T=$(mktemp -d)
CELS=( "0:150" "225:150" "450:150" "675:150" "0:610" "225:610" "450:610" "675:610" )
L=""
for i in 0 1 2 3 4 5 6 7; do
  IFS=: read x y <<< "${CELS[$i]}"; n=$(printf %02d $((i + 9)))
  ffmpeg -v error -y -i $R -vf "crop=200:190:$((x + 12)):$((y + 5)),scale=420:400" $T/r$i.png
  ffmpeg -v error -y -i $D/element-$n.png -vf "crop=330:314:135:40,scale=420:400" $T/o$i.png
  ffmpeg -v error -y -i $T/r$i.png -i $T/o$i.png -filter_complex "hstack,pad=iw+12:ih+12:6:6:gray" $T/p$i.png
  L="$L -i $T/p$i.png"
done
ffmpeg -v error -y $L -filter_complex "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack" -q:v 3 $O
rm -rf $T

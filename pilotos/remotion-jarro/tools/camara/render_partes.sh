#!/usr/bin/env bash
# Render retomável da câmara por beat: cada beat vira out/camara/partes/bNN.mp4; se cair, roda de novo e continua do beat que faltou.
# uso: tools/camara/render_partes.sh [--status]
cd "$(dirname "$0")/../.."
P=out/camara/partes; mkdir -p $P
# fronteiras dos 12 beats em quadros (BEATS de src/camara/roteiro.mjs, 30 fps)
B=(0 107 312 450 582 750 930 1029 1167 1308 1440 1626 1722)
for i in $(seq 0 11); do
  a=${B[$i]}; b=$(( ${B[$((i+1))]} - 1 )); f=$P/b$(printf %02d $i).mp4
  if [ "$1" = "--status" ]; then [ -s $f ] && echo "pronto  beat $i ($a-$b)" || echo "falta   beat $i ($a-$b)"; continue; fi
  [ -s $f ] && continue
  s=$(date +%s)
  npx remotion render build2 Camara $f.tmp.mp4 --frames=$a-$b --muted --concurrency=4 --gl=swangle --browser-executable=/opt/pw-browsers/chromium_headless_shell --timeout=300000 --log=error && mv $f.tmp.mp4 $f
  echo "beat $i ($a-$b) $(( $(date +%s) - s ))s" >> $P/tempos.txt
done
[ "$1" = "--status" ] && exit 0
ls $P/b*.mp4 | sed "s/^/file '/; s/$/'/; s|file 'out/camara/partes/|file '|" > $P/lista.txt
ffmpeg -y -v error -f concat -safe 0 -i $P/lista.txt -i public/camara2/mix.m4a -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/camara/bruto.mp4 && echo CONCAT_OK

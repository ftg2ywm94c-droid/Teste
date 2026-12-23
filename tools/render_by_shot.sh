#!/bin/bash
# Render retomável: uma tomada por vez em out/partes-<qualidade>/NN_<tomada>.mp4; tomadas prontas são puladas.
# Uso (qualquer pasta): bash tools/render_by_shot.sh <pasta-da-história> <draft|preview|final> [--status]
# --status: só lista as cenas prontas e as que faltam (não renderiza nada).
set -e
S=$(realpath "$1"); Q=$2; ENG=/home/user/nocodehack/animation-engine
P=$S/out/partes-$Q; mkdir -p "$P"
cd $ENG
SHOTS=$(PYTHONPATH=. .venv/bin/python -c "
import runpy,sys;sys.argv=['x'];g=runpy.run_path('$S/scene.py');print(' '.join(s.name for s in g['scene'].shots))")
if [ "$3" = "--status" ]; then
  i=0; ok=0; n=0
  for s in $SHOTS; do
    i=$((i+1)); n=$((n+1)); f=$(printf "%s/%02d_%s.mp4" "$P" $i "$s")
    if [ -s "$f" ]; then echo "pronta  $(printf %02d $i) $s"; ok=$((ok+1)); else echo "falta   $(printf %02d $i) $s"; fi
  done
  echo "STATUS $Q: $ok de $n cenas prontas"; exit 0
fi
i=0
for s in $SHOTS; do
  i=$((i+1)); f=$(printf "%s/%02d_%s.mp4" "$P" $i "$s")
  if [ -s "$f" ]; then echo "pula $s"; continue; fi
  xvfb-run -a -s "-screen 0 1280x1024x24" .venv/bin/python -m engine render "$S" --quality $Q --shot $s
  mv "$S/out/$Q.mp4" "$f"; echo "pronta $s"
done
ls "$P"/*.mp4 | sed "s/^/file '/; s/$/'/" > "$P/lista.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$P/lista.txt" -c copy "$S/out/$Q-video.mp4"
echo "FIM $Q"

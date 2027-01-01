#!/bin/bash
# Fila do rascunho da flecha (roda sozinha, em sequência, um trabalho pesado por vez depois do W1).
# Cada passo pula se o resultado já existe, então pode ser relançada depois de cair.
S=/tmp/claude-0/s/911050853812/scratchpad; B=$S/blender/blender-5.2.6-linux-x64/blender; cd "$(dirname "$0")"
export CACHE_DIR=$S/fl; C=$S/fl/chk; mkdir -p $C
run() { nome=$1; shift; [ -f $C/$nome.ok ] && return; echo "== $nome $(date +%H:%M)"; env "$@" > $C/$nome.log 2>&1 && touch $C/$nome.ok; echo "   fim $nome $(date +%H:%M)"; }
while pgrep -f "anim_W2.py -- $C 768" > /dev/null; do sleep 30; done          # checagem do W2B (grava mao_W3.json)
[ -f $C/check_W2B.md ] || run check_W2B CHECK=1 $B -b -P anim_W2.py -- $C 768 1020
run check_W3 CHECK=1 $B -b -P anim_W3.py -- $C 90 768
run check_W2A CHECK=1 $B -b -P anim_W2.py -- $C 48 108
run mov_W2A MOVIMENTO=1 $B -b -P anim_W2.py -- $C 48 108
run mov_W2B MOVIMENTO=1 $B -b -P anim_W2.py -- $C 768 1020
while pgrep -f "render_cenas.sh $S/fl/rasc W1" > /dev/null; do sleep 30; done
for c in W2A W3a W3b W2B W1; do RES=540x960 SPP=12 THREADS=4 ./render_cenas.sh $S/fl/rasc $c; done
./render_cenas.sh $S/fl/rasc --status

#!/bin/bash
# Tiro — render por cena, retomável (quadro pronto é pulado; cena pronta ganha marcador OK). Uma cena pesada por vez (fila de máquina).
# uso: render_cenas.sh <SAIDA> <spp> <res_scale>
O=$1; SPP=${2:-8}; RS=${3:-0.5}; B=/tmp/claude-0/s/911050853812/scratchpad/blender/blender-5.2.6-linux-x64/blender; cd /home/user/Teste/canal/tiro/bl
cena(){ n=$1; shift; [ -f $O/cena_$n/OK ] && return; mkdir -p $O/cena_$n; "$@" && touch $O/cena_$n/OK; }
cena fora  env THREADS=4 $B -b -P anim_tiro.py -- $O/cena_fora fora 0 114 $SPP $RS > $O/log_fora 2>&1
cena luva  env THREADS=4 ANIM=1 EXPO=-0.3 $B -b -P t4_luva.py -- $O/cena_luva $SPP $RS > $O/log_luva 2>&1
cena corte bash -c "env THREADS=4 $B -b -P anim_tiro.py -- $O/cena_corte corte 102 564 $SPP $RS > $O/log_corteA 2>&1 && env THREADS=4 $B -b -P anim_tiro.py -- $O/cena_corte corte 628 960 $SPP $RS > $O/log_corteB 2>&1"
touch $O/TUDO_OK

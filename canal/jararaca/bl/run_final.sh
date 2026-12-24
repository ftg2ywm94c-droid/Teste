#!/bin/bash
# Render final 1080x1920 nativo (ordem do Bruno, 15/12). Pula quadros já prontos; pode ser relançado quantas vezes for preciso.
S=/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad; B=$S/blender/blender-4.2.3-linux-x64/blender; R=$S/jf
cd "$(dirname "$0")"
job() { mkdir -p $R/$1; RES=1080x1920 SPP=${SPPX:-12} THREADS=4 OUTA=$R/$1 $B -b -noaudio -P $2 -- $3 $4 >> $R/$1.log 2>&1; }
job ext trilha_anim.py 0 113
job cor corte_anim.py 95 384
FASTB=1 job vas vaso.py 369 462
job cor corte_anim.py 447 540
job gen gengiva.py 525 628
job ext trilha_anim.py 615 888
job hos hospital.py 876 957
FASTB=1 job vas vaso.py 942 1011
job ext trilha_anim.py 996 1029
echo FIM

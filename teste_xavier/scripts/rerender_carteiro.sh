#!/usr/bin/env bash
# Refaz trechos do vídeo 30 após o pente fino: rerender_carteiro.sh LOTE:A:B ... (quadros A..B inclusive, sobrescreve NNNN.jpg do lote)
cd "$(dirname "$0")/.."; export TMPDIR=$PWD/.tmp REMOTION_TMP=$PWD/.tmp
DST=/home/user/Teste/projeto_videos3d/v2/ep30/frames; CH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome
for it in "$@"; do
  IFS=: read n a b <<< "$it"; tmp=out/carteiro_seq/re_${n}_$a; rm -rf "${tmp:?}"; mkdir -p $tmp; t0=$(date +%s)
  npx remotion render src/index.ts CarteiroShort $tmp --sequence --frames=$a-$b --image-format=jpeg --jpeg-quality=95 --concurrency=1 --bundle-cache=false \
    --gl=swangle --timeout=300000 --browser-executable=$CH --log=error > out/carteiro_seq/log_re_${n}_$a.txt 2>&1 || { echo "$n $a FALHOU"; continue; }
  i=$a; for f in $(ls $tmp/*.jpeg $tmp/*.jpg 2>/dev/null | sort -V); do mv "$f" $DST/$n/$(printf %04d $i).jpg; i=$((i+1)); done
  rm -rf "${tmp:?}" .tmp/remotion-webpack-bundle-* .tmp/org.chromium.Chromium.*
  echo "$n $a-$b ok em $(( $(date +%s)-t0 ))s"
done
echo FIM

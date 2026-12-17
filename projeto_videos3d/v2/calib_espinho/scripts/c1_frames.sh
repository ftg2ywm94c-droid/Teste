#!/usr/bin/env bash
# C1 (NÃO POSTAR): render 1080x1920 nativo dos quadros (1 aba, retomável por lote) -> conserto de quadros quebrados
S=/tmp/claude-0/s/595677426203/scratchpad; P=/home/user/Teste/projeto_videos3d; E=$P/v2/calib_espinho; R=$E/out; F=$E/frames
CH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome; mkdir -p $R $F; rm -f $R/c1frames.txt; L=$R/c1frames.log
cd /home/user/Teste/teste_xavier; export TMPDIR=$PWD/.tmp REMOTION_TMP=$PWD/.tmp; mkdir -p .tmp
rm -rf "${S:?}/bC1f"; npx remotion bundle src/index.ts --out-dir=$S/bC1f --log=error > $S/bC1f.log 2>&1 || { echo "ERRO bundle" > $R/c1frames.txt; exit 1; }
SHOTS=$(cd $E && python3 -c "import plan; print(' '.join(f'{s.name}:{s.a}:{s.b}' for s in plan.SHOTS))")
for it in $SHOTS; do
  IFS=: read n a b <<< "$it"; want=$((b-a)); D=$F/$n; mkdir -p $D
  have=$(find $D -name '*.jpg' -size +1k | wc -l); [ "$have" -ge "$want" ] && { echo "$n completo" >> $L; continue; }
  tmp=$S/c1f_tmp/$n; rm -rf "${tmp:?}"; mkdir -p $tmp; t0=$(date +%s)
  npx remotion render $S/bC1f CalibShort $tmp --sequence --frames=$a-$((b-1)) --image-format=jpeg --jpeg-quality=95 --concurrency=1 \
    --gl=swangle --timeout=600000 --browser-executable=$CH --log=error > $S/c1f_$n.log 2>&1 || { echo "ERRO lote $n" > $R/c1frames.txt; tail -5 $S/c1f_$n.log >> $L; exit 1; }
  i=$a; for f in $(ls $tmp/*.jpeg $tmp/*.jpg 2>/dev/null | sort -V); do mv "$f" $D/$(printf %04d $i).jpg; i=$((i+1)); done
  rm -rf .tmp/org.chromium.Chromium.*; echo "$n ok $(find $D -name '*.jpg' | wc -l) quadros em $(( $(date +%s)-t0 ))s" >> $L
done
cd $P
python3 $S/bad.py v2/calib_espinho/frames > $S/badC1.txt 2>/dev/null
if [ -s $S/badC1.txt ]; then
  echo "quebrados: $(wc -l < $S/badC1.txt)" >> $L
  for pass in 1 2 3; do
    while read lot f c; do fr=$((10#${f%.jpg}))
      (cd /home/user/Teste/teste_xavier && npx remotion still $S/bC1f CalibShort $S/fixC1.jpg --frame=$fr --image-format=jpeg --jpeg-quality=95 --gl=swangle --timeout=600000 --browser-executable=$CH --log=error > /dev/null 2>&1) && mv $S/fixC1.jpg $F/$lot/$f
    done < $S/badC1.txt
    python3 $S/bad.py v2/calib_espinho/frames > $S/badC1.txt 2>/dev/null; [ -s $S/badC1.txt ] || break
  done
  [ -s $S/badC1.txt ] && { echo "ERRO ainda há quadros quebrados" > $R/c1frames.txt; exit 1; }
fi
echo "varredura limpa" >> $L; echo "FIM 0" > $R/c1frames.txt

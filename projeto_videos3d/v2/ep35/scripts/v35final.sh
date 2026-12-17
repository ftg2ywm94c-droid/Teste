#!/usr/bin/env bash
# V35: render final 1080x1920 nativo (1 aba, retomável por lote) -> conserto de quadros quebrados -> som/legenda/mg -> montagem -> QC
S=/tmp/claude-0/s/595677426203/scratchpad; P=/home/user/Teste/projeto_videos3d; E=$P/v2/ep35; R=$E/out; F=$E/frames
CH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome; mkdir -p $R $F; rm -f $R/v35final.txt; L=$R/v35final.log
cd /home/user/Teste/teste_xavier; export TMPDIR=$PWD/.tmp REMOTION_TMP=$PWD/.tmp; mkdir -p .tmp
rm -rf "${S:?}/b35f"; npx remotion bundle src/index.ts --out-dir=$S/b35f --log=error > $S/b35f.log 2>&1 || { echo "ERRO bundle" > $R/v35final.txt; exit 1; }
SHOTS=$(cd $E && python3 -c "import plan; print(' '.join(f'{s.name}:{s.a}:{s.b}' for s in plan.SHOTS))")
for it in $SHOTS; do
  IFS=: read n a b <<< "$it"; want=$((b-a)); D=$F/$n; mkdir -p $D
  have=$(find $D -name '*.jpg' -size +1k | wc -l); [ "$have" -ge "$want" ] && { echo "$n completo" >> $L; continue; }
  tmp=$S/v35f_tmp/$n; rm -rf "${tmp:?}"; mkdir -p $tmp; t0=$(date +%s)
  npx remotion render $S/b35f JulianeShort $tmp --sequence --frames=$a-$((b-1)) --image-format=jpeg --jpeg-quality=95 --concurrency=1 \
    --gl=swangle --timeout=600000 --browser-executable=$CH --log=error > $S/v35f_$n.log 2>&1 || { echo "ERRO lote $n" > $R/v35final.txt; tail -5 $S/v35f_$n.log >> $L; exit 1; }
  i=$a; for f in $(ls $tmp/*.jpeg $tmp/*.jpg 2>/dev/null | sort -V); do mv "$f" $D/$(printf %04d $i).jpg; i=$((i+1)); done
  rm -rf .tmp/org.chromium.Chromium.*; echo "$n ok $(find $D -name '*.jpg' | wc -l) quadros em $(( $(date +%s)-t0 ))s" >> $L
done
cd $P
python3 $S/bad.py v2/ep35/frames > $S/bad35.txt 2>/dev/null
if [ -s $S/bad35.txt ]; then
  echo "quebrados: $(wc -l < $S/bad35.txt)" >> $L
  for pass in 1 2 3; do
    while read lot f c; do fr=$((10#${f%.jpg}))
      (cd /home/user/Teste/teste_xavier && npx remotion still $S/b35f JulianeShort $S/fix35.jpg --frame=$fr --image-format=jpeg --jpeg-quality=95 --gl=swangle --timeout=600000 --browser-executable=$CH --log=error > /dev/null 2>&1) && mv $S/fix35.jpg $F/$lot/$f
    done < $S/bad35.txt
    python3 $S/bad.py v2/ep35/frames > $S/bad35.txt 2>/dev/null; [ -s $S/bad35.txt ] || break
  done
  [ -s $S/bad35.txt ] && { echo "ERRO ainda há quadros quebrados" > $R/v35final.txt; exit 1; }
fi
echo "varredura limpa" >> $L
{ python3 v2/ep35/audio.py && EP=35 python3 v2/lib/tensao.py && EP=35 python3 v2/captions.py v2/ep35/legenda_texto.md narracao/35_vozes/N1_palavras.json v2/ep35/out/legenda.ass && \
  python3 v2/ep35/mograph.py && EP=35 OUT_NAME=35_juliane_caiu_presa_na_cadeira_1080x1920.mp4 python3 v2/assemble.py && \
  EP=35 python3 v2/qc.py v2/ep35/out/35_juliane_caiu_presa_na_cadeira_1080x1920.mp4 && cp v2/ep35/out/qc_report.json v2/ep35/qc_report_35.json; } >> $L 2>&1
echo "FIM $?" > $R/v35final.txt

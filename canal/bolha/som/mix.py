# Mixagem: voz (Mark) + música de biblioteca (~105 BPM) do 1º ao último quadro + efeitos reais no quadro do processo.
import subprocess, json
D = 34.5
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voz', V)
SNAPS = [9.07, 9.51, 9.99, 10.24, 10.58, 10.81, 11.05, 11.37, 11.66, 11.99, 12.25, 12.69, 13.07]   # = LTS do corte_bolha.py
# (arquivo, início s, dB relativo à voz, duração, fade-in)
EV = [('musica', 0.0, -19, D, 0.05),
      ('rua', 0.0, -27, 7.6, 0.05), ('passos', 0.0, -21, 7.3, 0.05), ('whoosh', 6.2, -28, 1.6, 0.1),
      ('atrito', 8.1, -27, 5.0, 0.3), ('atrito', 17.7, -29, 4.2, 0.3),
      ('enche', 13.85, -25, 4.0, 0.2), ('aperta', 18.75, -28, 1.2, 0), ('aperta', 20.3, -29, 1.2, 0),
      ('brilho', 22.3, -29, 1.5, 0.1), ('brilho', 24.1, -30, 1.5, 0.1), ('enche', 26.7, -31, 2.6, 0.3),
      ('racha', 29.9, -24, 1.5, 0), ('cai', 30.35, -26, 1.2, 0), ('cai', 30.8, -27, 1.2, 0),
      ('whoosh', 31.5, -28, 1.6, 0.1), ('rua', 31.7, -28, 2.8, 0.4), ('passos', 31.9, -23, 2.6, 0.3)]
EV += [('estalo', t, -26 - (i % 3), 0.5, 0) for i, t in enumerate(SNAPS)]
L = {n: lufs('%s.mp3' % n) for n in set(e[0] for e in EV)}
inp = ['-i', 'voice.wav']; fl = []; labels = []
for k, (n, st, rel, dur, fi) in enumerate(EV):
    inp += ['-i', '%s.mp3' % n]; g = (V + rel) - L[n]; fo = min(0.8, dur * 0.3) if n != 'musica' else 0.6
    fl.append('[%d:a]atrim=0:%g,asetpts=N/SR/TB,afade=t=in:d=%g,afade=t=out:st=%g:d=%g,aresample=44100,aformat=channel_layouts=stereo,volume=%.2fdB,adelay=%d|%d[s%d]'
              % (k + 1, dur, max(fi, 0.005), max(0, dur - fo), fo, g, st * 1000, st * 1000, k))
    labels.append('[s%d]' % k)
fl.append(''.join(labels) + 'amix=inputs=%d:normalize=0:duration=longest[bg]' % len(labels))
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur=%g,asplit=2[v1][v2]' % D)
fl.append('[bg][v1]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350[duck]')
fl.append('[v2][duck]amix=inputs=2:normalize=0,atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11[out]' % D)
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '44100', 'final.wav'], check=True)
print('final', lufs('final.wav'))

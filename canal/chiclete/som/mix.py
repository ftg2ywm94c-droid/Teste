import subprocess, json
D = 43.7
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voz.wav'); print('voz', V)
# (arquivo, início s, dB relativo à voz, duração, fade-in)  -- tempos da linha do tempo da animação
EV = [('musica', 0.0, -19, D, 0.05),
      ('chew', 0.0, -30, 2.2, 0.05), ('gulp', 2.25, -22, 0.8, 0), ('pages', 4.89, -29, 2.4, 0.05), ('plop', 5.8, -25, 0.6, 0),
      ('splash', 10.4, -24, 1.2, 0), ('fizz', 11.3, -33, 2.5, 0.3), ('tap', 16.66, -29, 0.6, 0), ('fizz', 19.5, -33, 2.5, 0.3),
      ('gurgle', 24.5, -28, 3.0, 0.2), ('squish', 27.45, -27, 0.6, 0), ('squish', 30.94, -28, 0.6, 0), ('squish', 31.72, -28, 0.6, 0),
      ('squish', 32.52, -28, 0.6, 0), ('whoosh', 35.9, -28, 1.6, 0.1), ('whoosh', 38.4, -31, 1.6, 0.1), ('sigh', 39.15, -24, 1.2, 0.05)]
L = {n: lufs('%s.mp3' % n) for n in set(e[0] for e in EV)}
inp = ['-i', 'voz.wav']; fl = []; labels = []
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

import subprocess, json
D = 34.3
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início s, dB relativo à voz, duração, fade-in)  -- tempos da linha do tempo da animação
EV = [('musica', 0.0, -19, D, 0.05),
      ('forest', 0.0, -27, 3.9, 0.05), ('forest', 20.5, -29, 9.2, 0.3), ('forest', 33.2, -28, 1.1, 0.1),
      ('leaves', 0.82, -24, 1.0, 0), ('hiss', 1.5, -27, 1.2, 0.05), ('strike', 2.58, -22, 0.8, 0),
      ('whoosh', 3.25, -30, 1.6, 0.1), ('drip', 5.55, -27, 1.0, 0), ('fizz', 8.9, -29, 1.8, 0.1),
      ('pop', 11.45, -25, 0.5, 0), ('pop', 11.67, -26, 0.5, 0), ('pop', 11.91, -25, 0.5, 0),
      ('whoosh', 12.3, -28, 1.6, 0.1), ('flow', 12.45, -27, 2.9, 0.2), ('fizz', 12.9, -31, 1.3, 0.1),
      ('whoosh', 14.95, -31, 1.6, 0.1), ('drop', 16.46, -26, 0.8, 0), ('whoosh', 17.55, -30, 1.6, 0.1),
      ('whoosh', 20.45, -27, 1.6, 0.05), ('clock', 20.65, -31, 2.8, 0.2), ('whoosh', 23.5, -29, 1.6, 0.1),
      ('shimmer', 26.3, -27, 1.2, 0.05), ('whoosh', 27.1, -29, 1.6, 0.1), ('cloth', 27.5, -24, 1.2, 0), ('swell', 28.3, -29, 1.0, 0.1),
      ('whoosh', 29.25, -30, 1.6, 0.1), ('ivdrip', 29.62, -27, 0.6, 0), ('ivdrip', 30.17, -28, 0.6, 0), ('ivdrip', 30.72, -28, 0.6, 0), ('ivdrip', 31.27, -29, 0.6, 0),
      ('whoosh', 31.45, -29, 1.6, 0.1), ('flow', 31.6, -28, 2.0, 0.2), ('stick', 32.0, -26, 1.0, 0),
      ('whoosh', 33.25, -30, 1.6, 0.1), ('leaves', 33.95, -26, 0.35, 0)]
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


import subprocess, json
D = 50.4
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voz.wav'); print('voz', V)
# (arquivo, início s, dB relativo à voz, duração, fade-in)  -- tempos da linha do tempo da animação
EV = [('musica', 0.0, -19, D, 0.05),
      ('wind', 0.0, -32, 4.0, 0.3), ('crava', 4.56, -25, 0.5, 0), ('whoosh', 5.0, -29, 1.6, 0.1),
      ('gulp', 7.19, -29, 2.6, 0.2), ('drip', 10.63, -29, 1.8, 0.05), ('whoosh', 16.0, -27, 1.6, 0.1),
      ('whoosh', 22.45, -30, 1.6, 0.1), ('clock', 23.35, -28, 1.5, 0.05), ('whoosh', 24.75, -30, 1.6, 0.1),
      ('whoosh', 29.9, -29, 1.6, 0.1), ('stretch', 30.92, -27, 2.6, 0.1), ('clock', 31.3, -30, 4.2, 0.1),
      ('pulse', 31.6, -31, 1.0, 0.05), ('pulse', 32.05, -31, 1.0, 0.05), ('pulse', 32.55, -31, 1.0, 0.05), ('stretch', 33.4, -30, 2.6, 0.1),
      ('whoosh', 36.45, -31, 1.6, 0.1), ('wind', 37.0, -34, 4.0, 0.4), ('click', 41.4, -24, 0.5, 0), ('pop', 42.3, -27, 0.7, 0),
      ('drop', 45.3, -25, 0.6, 0), ('tick', 46.58, -30, 3.0, 0.1), ('wind', 46.4, -34, 4.0, 0.5)]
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

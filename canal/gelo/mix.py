import subprocess, json
D = 55.2
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voice', V)
# (arquivo, início, dB relativo à voz, duração, fade-in)
EV = [('wind', 0.0, -27, 21.8, 0.8), ('wind', 21.4, -27, 21.8, 0.8), ('wind', 42.8, -27, D - 42.8, 0.8),
      ('steps', 0.0, -27, 4.6, 0.1), ('creak', 5.45, -23, 2.2, 0), ('plunge', 6.25, -22, 2.5, 0), ('chunks', 7.2, -29, 4.0, 0.3),
      ('slosh', 8.5, -29, 7.0, 0.5), ('whoosh', 10.1, -28, 1.4, 0), ('gasp', 13.2, -25, 1.2, 0), ('under', 15.8, -27, 3.5, 0.2),
      ('cough', 19.55, -25, 2.0, 0), ('slosh', 21.0, -30, 12.0, 0.6), ('heart', 20.5, -26, 6.0, 0.3), ('pant', 23.3, -27, 4.5, 0.2),
      ('whoosh', 26.1, -28, 1.4, 0), ('calm', 28.7, -27, 3.0, 0.2), ('shiver', 37.0, -29, 3.0, 0.3), ('slosh', 33.0, -31, 12.0, 0.6),
      ('whoosh', 40.1, -28, 1.4, 0), ('climb', 45.9, -25, 3.5, 0.1), ('roll', 49.9, -26, 2.5, 0.1), ('whoosh', 52.5, -28, 1.4, 0), ('crack2', 53.55, -24, 1.0, 0)]
L = {n: lufs('sfx/%s.mp3' % n) for n in set(e[0] for e in EV)}
inp = ['-i', 'voice.wav']; fl = []; labels = []
for k, (n, st, rel, dur, fi) in enumerate(EV):
    inp += ['-i', 'sfx/%s.mp3' % n]; g = (V + rel) - L[n]
    fo = min(0.8, dur * 0.3)
    fl.append('[%d:a]atrim=0:%g,asetpts=N/SR/TB,afade=t=in:d=%g,afade=t=out:st=%g:d=%g,aresample=44100,aformat=channel_layouts=stereo,volume=%.2fdB,adelay=%d|%d[s%d]'
              % (k + 1, dur, max(fi, 0.005), max(0, dur - fo), fo, g, st * 1000, st * 1000, k))
    labels.append('[s%d]' % k)
fl.append(''.join(labels) + 'amix=inputs=%d:normalize=0:duration=longest[sfx]' % len(labels))
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur=%g,asplit=2[v1][v2]' % D)
fl.append('[sfx][v1]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[duck]')
fl.append('[v2][duck]amix=inputs=2:normalize=0,atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11[out]' % D)
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '44100', 'final.wav'], check=True)
print('final', lufs('final.wav'), 'events', len(EV))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'final.wav', '-b:a', '160k', 'final.mp3'], check=True)

import subprocess, json
D = 32.8
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início s, dB relativo à voz, duração, fade-in)  -- tempos da linha do tempo da animação
EV = [('musica', 0.0, -19, D, 0.05),
      ('pierce', 0.40, -27, 0.6, 0), ('pierce', 1.07, -28, 0.6, 0), ('pierce', 1.63, -27, 0.6, 0), ('pierce', 2.15, -28, 0.6, 0), ('pierce', 2.66, -27, 0.6, 0), ('pierce', 3.20, -28, 0.6, 0), ('pierce', 3.80, -27, 0.6, 0), ('pierce', 4.58, -28, 0.6, 0),
      ('pull', 5.85, -26, 1.4, 0.05), ('cinch', 7.35, -25, 0.5, 0),
      ('whoosh', 8.3, -30, 1.6, 0.1), ('whoosh', 12.9, -28, 1.6, 0.1),
      ('squish', 15.79, -29, 0.6, 0), ('squish', 16.25, -30, 0.6, 0), ('squish', 16.7, -30, 0.6, 0),
      ('creak', 17.95, -29, 2.4, 0.2), ('creak', 20.4, -29, 1.4, 0.1), ('whoosh', 21.6, -30, 1.6, 0.1),
      ('pulse', 24.07, -30, 1.0, 0.05), ('pulse', 24.9, -31, 1.0, 0.05), ('whoosh', 25.5, -28, 1.6, 0.1),
      ('rustle', 26.5, -31, 1.5, 0.2), ('snip', 29.48, -24, 0.5, 0), ('slideout', 29.94, -26, 1.2, 0.05), ('whoosh', 31.2, -30, 1.6, 0.1)]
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


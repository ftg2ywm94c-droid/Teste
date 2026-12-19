import subprocess, json
D = 43.3
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voice', V)
# (arquivo, início, dB relativo à voz, duração, fade-in)
EV = [('rain', 0.0, -26, 21.8, 0.4), ('rain', 21.4, -26, D - 21.4, 0.8), ('steps', 0.3, -27, 3.4, 0.1), ('beeps', 4.4, -26, 1.6, 0),
      ('whoosh', 5.9, -27, 1.4, 0), ('pry', 13.5, -25, 7.0, 0.1), ('panel', 14.85, -23, 1.5, 0), ('sensor', 16.17, -26, 0.5, 0),
      ('sensor', 17.04, -26, 0.5, 0), ('sensor', 17.72, -26, 0.5, 0), ('chirp', 18.3, -27, 1.0, 0), ('pop', 20.5, -22, 2.5, 0),
      ('bar', 21.1, -24, 1.2, 0), ('whoosh', 22.8, -27, 1.4, 0), ('rustle', 26.3, -27, 1.5, 0.05), ('rustle', 29.4, -27, 1.5, 0.05),
      ('glove', 30.4, -26, 0.8, 0), ('siren', 30.4, -28, 6.0, 1.5), ('whoosh', 32.9, -27, 1.4, 0), ('brake', 33.3, -25, 2.2, 0),
      ('door', 35.45, -24, 1.0, 0), ('run', 37.25, -25, 5.5, 0.1), ('shout', 37.9, -26, 1.2, 0), ('slap', 39.95, -23, 0.8, 0)]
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

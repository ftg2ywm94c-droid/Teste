import subprocess, json
D = 57.8
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voice', V)
# (arquivo, início, dB relativo à voz, duração, fade-in)
EV = [('rain', 0.0, -25, 5.8, 0.4), ('rainin', 4.9, -29, 22.0, 0.8), ('rain', 26.2, -25, 22.0, 0.8), ('rain', 47.6, -25, D - 47.6, 0.8),
      ('whoosh', 4.3, -26, 1.4, 0), ('saw', 8.7, -26, 9.1, 0.15), ('sawslip', 16.5, -26, 1.4, 0.1), ('clatter', 17.95, -22, 1.2, 0),
      ('whoosh', 26.4, -25, 1.4, 0), ('steps', 26.7, -25, 4.4, 0.1), ('jump', 33.6, -23, 1.0, 0), ('jump', 34.4, -23, 1.0, 0),
      ('whoosh', 35.9, -26, 1.4, 0), ('hum', 37.4, -30, 9.8, 0.8), ('detect', 42.95, -24, 1.0, 0), ('fence', 46.6, -23, 1.5, 0),
      ('alarm', 46.9, -27, D - 46.9, 0.3), ('doors', 50.3, -22, 3.0, 0), ('whoosh', 48.5, -27, 1.4, 0), ('spot', 52.45, -22, 1.6, 0)]
h = 19.5
while h <= 26.3 + 1e-6:
    EV.append(('chip', h, -24, 0.6, 0))
    if h >= 24.0: EV.append(('sensor', h + 0.05, -27, 0.5, 0))
    h += 0.62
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

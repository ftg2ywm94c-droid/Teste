import subprocess, json, re
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voice', V)
# (arquivo, início, dB relativo à voz, duração máx)
EV = [('amb', 0.0, -33, 22), ('amb', 21.8, -33, 22), ('amb', 43.6, -33, 15),
      ('steps', 0.1, -25, 4.3), ('bagdrop', 4.25, -21, 1.2), ('whoosh', 6.7, -24, 1.4), ('xray', 7.0, -28, 2), ('clunk', 9.8, -19, 2.2),
      ('whoosh', 12.1, -25, 1.4), ('drillmetal', 13.0, -24, 6.6), ('glass', 19.4, -19, 1.6), ('bolts', 20.45, -19, 1.2),
      ('whoosh', 24.3, -24, 1.4), ('hammerdrill', 25.7, -25, 6.0), ('hammerdrill', 31.6, -27, 4.9), ('rebar', 28.4, -23, 2.6),
      ('rumble', 31.2, -23, 3.0), ('beep', 34.2, -26, 3.0), ('whoosh', 35.95, -24, 1.4), ('keypad', 38.45, -23, 1.6), ('deny', 39.95, -20, 1.0),
      ('whoosh', 41.2, -25, 1.4), ('tick', 41.6, -26, 4.0), ('fog', 45.55, -21, 5.0), ('siren', 51.3, -25, 6.0), ('whoosh', 52.9, -23, 1.4), ('cash', 55.3, -25, 1.5)]
L = {n: lufs('sfx/%s.mp3' % n) for n in set(e[0] for e in EV)}
print(L)
inp = ['-i', 'voice.wav']; fl = []; labels = []
for k, (n, st, rel, dur) in enumerate(EV):
    inp += ['-i', 'sfx/%s.mp3' % n]; g = (V + rel) - L[n]
    fl.append('[%d:a]atrim=0:%g,afade=t=out:st=%g:d=0.25,aresample=44100,aformat=channel_layouts=stereo,volume=%.2fdB,adelay=%d|%d[s%d]' % (k + 1, dur, max(0, dur - 0.25), g, st * 1000, st * 1000, k))
    labels.append('[s%d]' % k)
fl.append(''.join(labels) + 'amix=inputs=%d:normalize=0:duration=longest[sfx]' % len(labels))
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur=58.6,asplit=2[v1][v2]')
fl.append('[sfx][v1]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[duck]')
fl.append('[v2][duck]amix=inputs=2:normalize=0,atrim=0:58.6,loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '44100', 'final.wav'], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'final.wav', '-b:a', '160k', 'final.mp3'], check=True)
print('final', lufs('final.wav'))

import subprocess, json
D = 32.1
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início s, dB relativo à voz, duração, fade-in) -- tempos da linha do tempo do vídeo
EV = [('musica.mp3', 0.0, -19, D, 0.05),
      ('room.mp3', 0.0, -30, 6.1, 0.05), ('room.mp3', 26.2, -30, 5.9, 0.4),
      ('buzz.mp3', 0.0, -27, 2.32, 0.05),
      ('land.mp3', 2.28, -25, 0.5, 0), ('whoosh.mp3', 5.65, -31, 1.6, 0.1),
      ('fold.mp3', 6.15, -26, 0.7, 0), ('fold.mp3', 7.5, -28, 0.7, 0),
      ('tic.mp3', 10.85, -27, 0.45, 0), ('tic.mp3', 11.85, -28, 0.45, 0), ('tic.mp3', 12.85, -27, 0.45, 0), ('tic.mp3', 13.85, -28, 0.45, 0), ('tic.mp3', 14.85, -27, 0.45, 0),
      ('flow.mp3', 17.6, -29, 6.0, 0.3), ('flow.mp3', 23.4, -29, 3.0, 0.2),
      ('saliva.mp3', 20.05, -25, 2.5, 0.05), ('saliva.mp3', 22.2, -27, 1.8, 0.05),
      ('suck.mp3', 24.1, -24, 2.3, 0.05), ('whoosh.mp3', 26.15, -31, 1.6, 0.1),
      ('fold.mp3', 30.25, -29, 0.7, 0)]
FG = [('zumbido_gancho.wav', 0.0, -15, 2.6, 0.01), ('zumbido_decola.wav', 30.95, -17, 1.15, 0.05)]   # zumbido fora do ducking
L = {n: lufs(n) for n in set(e[0] for e in EV + FG)}
inp = ['-i', 'voice.wav']; fl = []; bg = []; fg = []
def add(k, n, st, rel, dur, fi, lab):
    g = (V + rel) - L[n]; fo = min(0.8, dur * 0.3) if n != 'musica.mp3' else 0.6
    if n.startswith('zumbido'): fo = 0.02 if 'gancho' in n else 0.4
    fl.append('[%d:a]atrim=0:%g,asetpts=N/SR/TB,afade=t=in:d=%g,afade=t=out:st=%g:d=%g,aresample=44100,aformat=channel_layouts=stereo,volume=%.2fdB,adelay=%d|%d[%s]'
              % (k, dur, max(fi, 0.005), max(0, dur - fo), fo, g, st * 1000, st * 1000, lab))
for i, e in enumerate(EV): inp += ['-i', e[0]]; add(len(inp) // 2 - 1, *e, 'b%d' % i); bg.append('[b%d]' % i)
for i, e in enumerate(FG): inp += ['-i', e[0]]; add(len(inp) // 2 - 1, *e, 'f%d' % i); fg.append('[f%d]' % i)
fl.append(''.join(bg) + 'amix=inputs=%d:normalize=0:duration=longest[bg]' % len(bg))
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur=%g,asplit=2[v1][v2]' % D)
fl.append('[bg][v1]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=350[duck]')
fl.append('[v2][duck]' + ''.join(fg) + 'amix=inputs=%d:normalize=0,atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11[out]' % (2 + len(fg), D))
subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '44100', 'final.wav'], check=True)
print('final', lufs('final.wav'))

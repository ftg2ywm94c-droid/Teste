"""Mix da toupeira: voz Mark -14 LUFS na frente (entra em 0,60 s), efeitos por passo (nenhum igual), música mínima com ducking."""
import subprocess, json
D = 31.2; VOFF = 0.60
def run(a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + a, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
for n in ('amb_jardim', 'musica'):         # 20-22 s: emenda de duas cópias com crossfade de 3 s -> 32 s sem corte audível
    run(['-i', n + '.mp3', '-i', n + '.mp3', '-filter_complex', '[0:a][1:a]acrossfade=d=3:c1=tri:c2=tri,atrim=0:%g' % (D + 0.5), n + '_32.wav'])
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início no vídeo s, dB relativo à voz, duração, fade-in, início dentro do arquivo s, tom)
EV = [('musica_32.wav', 0.0, -21, D, 0.3, 0, 1.0),
      ('amb_jardim_32.wav', 0.0, -24, 15.4, 0.2, 0, 1.0),
      ('terra.mp3', 0.30, -20, 2.0, 0.05, 0, 1.0),
      ('raiz.mp3', 0.95, -24, 0.5, 0.0, 0, 1.0),
      ('acende.mp3', 3.20, -22, 1.0, 0.05, 0, 1.0),
      ('mas.mp3', 4.75, -20, 0.8, 0.0, 0, 1.0),
      ('osso.mp3', 7.10, -21, 0.5, 0.0, 0, 1.0),
      ('junta1.mp3', 11.55, -22, 0.5, 0.0, 0, 1.0), ('junta2.mp3', 11.75, -23, 0.5, 0.0, 0, 1.0), ('junta3.mp3', 11.95, -22, 0.5, 0.0, 0, 1.0),
      ('junta4.mp3', 12.15, -23, 0.5, 0.0, 0, 1.0), ('junta5.mp3', 12.35, -22, 0.5, 0.0, 0, 1.0),
      ('agua.mp3', 14.70, -22, 7.3, 0.5, 0, 1.0),
      ('cresce.mp3', 18.30, -22, 2.4, 0.2, 0, 1.0),
      ('baque.mp3', 23.02, -19, 0.6, 0.0, 0, 1.0),
      ('rasga.mp3', 24.98, -19, 1.6, 0.02, 0, 1.0),
      ('puxa.mp3', 26.38, -21, 1.2, 0.05, 0, 1.0),
      ('desaba.mp3', 27.55, -20, 1.0, 0.02, 0, 1.0),
      ('amb_jardim_32.wav', 29.35, -24, 1.85, 0.4, 5.0, 1.0),
      ('vento.mp3', 29.30, -24, 1.9, 0.3, 0, 1.0)]
L = {n: lufs(n) for n in set(e[0] for e in EV)}
inp = ['-i', 'voice.wav']; fl = []; bg = []
for i, (n, st, rel, dur, fi, ss, tom) in enumerate(EV):
    inp += ['-i', n]; k = i + 1
    g = (V + rel) - L[n]; fo = 0.8 if n.endswith('_32.wav') else min(0.4, dur * 0.3)
    fl.append('[%d:a]aresample=44100,atrim=%g:%g,asetpts=N/SR/TB,afade=t=in:d=%g,afade=t=out:st=%g:d=%g,aformat=channel_layouts=stereo,volume=%.2fdB,adelay=%d|%d[b%d]'
              % (k, ss, ss + dur, max(fi, 0.005), max(0, dur - fo), fo, g, st * 1000, st * 1000, i))
    bg.append('[b%d]' % i)
fl.append(''.join(bg) + 'amix=inputs=%d:normalize=0:duration=longest[bg]' % len(bg))
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,adelay=%d|%d,apad=whole_dur=%g,asplit=2[v1][v2]' % (VOFF * 1000, VOFF * 1000, D))
fl.append('[bg][v1]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=300[duck]')
fl.append('[v2][duck]amix=inputs=2:normalize=0,atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11[out]' % D)
run(inp + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '44100', 'final.wav'])
with open('loudness.md', 'w') as f:
    f.write('# Loudness e efeitos — Toupeira\n\n')
    f.write('- Voz Mark isolada: %.1f LUFS (entra em 0,60 s; a mixagem total é normalizada para -14 LUFS, TP -1,5 dB; voz sem aceleração)\n' % V)
    f.write('- Mix final (`final.wav`): **%.1f LUFS**\n\n' % lufs('final.wav'))
    f.write('| Início (s) | Efeito | dB relativo à voz | Duração (s) |\n|---|---|---|---|\n')
    for n, st, rel, dur, fi, ss, tom in EV:
        f.write('| %.2f | %s | %d | %.2f |\n' % (st, n.split('.')[0], rel, dur))
print(open('loudness.md').read())

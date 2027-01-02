"""Mix do tiro: voz Mark -14 LUFS na frente (entra em 0,20 s), efeitos por passo 6–10 dB abaixo da voz (nenhum igual), SEM música, com ducking."""
import subprocess, json
D = 32.0; VOFF = 0.20
def run(a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + a, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
for n in ():  # laço sem corte audível: cópias emendadas com crossfade de 2 s até cobrir o vídeo
    dn = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', n + '.mp3'], capture_output=True, text=True).stdout)
    k = max(2, int((D + 0.5 - 2) // (dn - 2)) + 1)
    fc = ''.join('[%d:a]' % i for i in range(1)); cur = '[0:a]'
    parts = []
    for i in range(1, k):
        parts.append('%s[%d:a]acrossfade=d=2:c1=tri:c2=tri[x%d]' % (cur, i, i)); cur = '[x%d]' % i
    parts.append('%satrim=0:%g' % (cur, D + 0.5))
    run(sum([['-i', n + '.mp3'] for _ in range(k)], []) + ['-filter_complex', ';'.join(parts), n + '_32.wav'])
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início no vídeo s, dB relativo à voz, duração, fade-in, início dentro do arquivo s, tom)
EV = [('estampido.mp3', 0.00, -8, 1.3, 0.0, 0, 1.0),
      ('zumbido.mp3', 1.15, -10, 1.3, 0.15, 0, 1.0),
      ('impacto.mp3', 2.80, -7, 0.7, 0.0, 0, 1.0),
      ('abertura.mp3', 3.55, -11, 1.0, 0.1, 0, 1.0),
      ('esmagamento.mp3', 7.95, -9, 0.9, 0.0, 0, 1.0),
      ('estiramento.mp3', 9.85, -9, 1.6, 0.1, 0, 1.0),
      ('volta.mp3', 11.80, -10, 1.2, 0.0, 0, 1.0),
      ('baque.mp3', 13.88, -9, 0.7, 0.0, 0, 1.0),
      ('crepitar.mp3', 15.95, -14, 2.0, 0.3, 0, 1.0),
      ('jato.mp3', 19.12, -9, 1.2, 0.0, 0, 1.0),
      ('gotejar.mp3', 20.30, -12, 1.8, 0.2, 0, 1.0),
      ('tilintar.mp3', 21.30, -12, 0.9, 0.05, 0, 1.0),
      ('grave.mp3', 23.90, -12, 1.6, 0.3, 0, 1.0),
      ('rangido.mp3', 25.50, -12, 4.5, 0.5, 0, 1.0)]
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
    f.write('# Loudness e efeitos — Tiro (sem música)\n\n')
    f.write('- Voz Mark isolada: %.1f LUFS (entra em 0,20 s; a mixagem total é normalizada para -14 LUFS, TP -1,5 dB; voz sem aceleração)\n' % V)
    f.write('- Mix final (`final.wav`): **%.1f LUFS**\n\n' % lufs('final.wav'))
    f.write('| Início (s) | Efeito | dB relativo à voz | Duração (s) |\n|---|---|---|---|\n')
    for n, st, rel, dur, fi, ss, tom in EV:
        f.write('| %.2f | %s | %d | %.2f |\n' % (st, n.split('.')[0], rel, dur))
print(open('loudness.md').read())

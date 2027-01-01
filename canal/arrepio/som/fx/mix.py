"""Mix do arrepio: voz Mark -14 LUFS na frente (entra em 0,20 s), efeitos por passo (nenhum igual), música mínima com ducking."""
import subprocess, json
D = 36.0; VOFF = 0.20
def run(a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + a, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
for n in ('musica', 'pele_amb', 'frio_amb'):  # laço sem corte audível: cópias emendadas com crossfade de 2 s até cobrir o vídeo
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
EV = [('musica_32.wav', 0.0, -22, D, 0.3, 0, 1.0),
      ('frio_amb_32.wav', 0.0, -25, 3.4, 0.05, 0, 1.0),
      ('vento.mp3', 0.0, -18, 2.0, 0.05, 0, 1.0),
      ('esfrega.mp3', 1.80, -20, 1.76, 0.05, 0, 1.0),
      ('pele_amb_32.wav', 3.00, -28, 33.0, 0.6, 0, 1.0),
      ('microestalo.mp3', 3.95, -22, 0.6, 0.0, 0, 1.0),
      ('mas.mp3', 4.85, -20, 0.8, 0.02, 0, 1.0),
      ('pulso.mp3', 13.30, -21, 1.6, 0.0, 0, 1.0),
      ('contrai.mp3', 15.25, -19, 1.0, 0.02, 0, 1.0),
      ('pop.mp3', 22.70, -20, 0.68, 0.0, 0, 1.0),
      ('ar.mp3', 24.00, -24, 3.0, 0.2, 0, 1.0),
      ('onda_pops.mp3', 27.80, -21, 4.0, 0.0, 0, 1.0),
      ('acorde.mp3', 34.90, -22, 1.1, 0.0, 0, 1.0)]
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
    f.write('# Loudness e efeitos — Arrepio\n\n')
    f.write('- Voz Mark isolada: %.1f LUFS (entra em 0,20 s; a mixagem total é normalizada para -14 LUFS, TP -1,5 dB; voz sem aceleração)\n' % V)
    f.write('- Mix final (`final.wav`): **%.1f LUFS**\n\n' % lufs('final.wav'))
    f.write('| Início (s) | Efeito | dB relativo à voz | Duração (s) |\n|---|---|---|---|\n')
    for n, st, rel, dur, fi, ss, tom in EV:
        f.write('| %.2f | %s | %d | %.2f |\n' % (st, n.split('.')[0], rel, dur))
print(open('loudness.md').read())

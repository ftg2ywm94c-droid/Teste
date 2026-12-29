"""Mix do cachalote: voz Mark -14 LUFS na frente (entra em 0,30 s), efeitos por passo (nenhum igual), música mínima com ducking."""
import subprocess, json
D = 36.3; VOFF = 0.30
def run(a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + a, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
for n in ('garganta_amb', 'musica'):         # 20-22 s: emenda de duas cópias com crossfade de 3 s -> 32 s sem corte audível
    run(['-i', n + '.mp3', '-i', n + '.mp3', '-filter_complex', '[0:a][1:a]acrossfade=d=3:c1=tri:c2=tri,atrim=0:%g' % (D + 0.5), n + '_32.wav'])
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início no vídeo s, dB relativo à voz, duração, fade-in, início dentro do arquivo s, tom)
EV = [('musica_32.wav', 0.0, -22, D, 0.3, 0, 1.0),
      ('mar_amb.mp3', 0.0, -22, 2.75, 0.05, 0, 1.0),
      ('cabeca_sobe.mp3', 0.05, -18, 2.2, 0.05, 0, 1.0),
      ('mandibula.mp3', 1.10, -17, 1.6, 0.05, 0, 1.0),
      ('boca_amb.mp3', 2.15, -24, 2.75, 0.4, 0, 1.0),
      ('lingua.mp3', 2.30, -19, 1.2, 0.02, 0, 1.0),
      ('escorrega.mp3', 3.40, -20, 0.9, 0.02, 0, 1.0),
      ('mas.mp3', 4.19, -20, 0.8, 0.0, 0, 1.0),
      ('engole.mp3', 4.55, -17, 1.4, 0.05, 0, 1.0),
      ('garganta_amb_32.wav', 4.60, -24, 20.6, 0.8, 0, 1.0),
      ('contorno.mp3', 7.90, -24, 1.0, 0.05, 0, 1.0),
      ('anel_abre.mp3', 12.83, -20, 2.4, 0.1, 0, 1.0),
      ('barra.mp3', 13.35, -26, 0.5, 0.0, 0, 1.0),
      ('onda1.mp3', 18.70, -18, 1.9, 0.1, 0, 1.0),
      ('onda2.mp3', 20.50, -18, 1.9, 0.1, 0, 1.0),
      ('onda3.mp3', 22.30, -19, 2.1, 0.1, 0, 1.0),
      ('onda4.mp3', 24.40, -20, 1.6, 0.1, 0, 1.0),
      ('chega.mp3', 25.40, -19, 1.0, 0.02, 0, 1.0),
      ('contrai.mp3', 25.60, -19, 3.6, 0.2, 0, 1.0),
      ('acido.mp3', 30.00, -22, 6.0, 0.6, 0, 1.0),
      ('apaga.mp3', 33.30, -23, 1.5, 0.1, 0, 1.0)]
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
    f.write('# Loudness e efeitos — Cachalote\n\n')
    f.write('- Voz Mark isolada: %.1f LUFS (entra em 0,30 s; a mixagem total é normalizada para -14 LUFS, TP -1,5 dB; voz sem aceleração)\n' % V)
    f.write('- Mix final (`final.wav`): **%.1f LUFS**\n\n' % lufs('final.wav'))
    f.write('| Início (s) | Efeito | dB relativo à voz | Duração (s) |\n|---|---|---|---|\n')
    for n, st, rel, dur, fi, ss, tom in EV:
        f.write('| %.2f | %s | %d | %.2f |\n' % (st, n.split('.')[0], rel, dur))
print(open('loudness.md').read())

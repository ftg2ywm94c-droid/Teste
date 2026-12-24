"""Mix do tubarão: voz -14 LUFS na frente, efeitos por passo (nenhum igual), música mínima com ducking."""
import subprocess, json
D = 33.0
def run(a): subprocess.run(['ffmpeg', '-y', '-hide_banner', '-v', 'error'] + a, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); v = float(j['input_i']); return v if v > -70 else -40
# ambiente e música têm 20-22 s: emenda de duas cópias com crossfade de 3 s -> 33 s sem corte audível
for n in ('amb', 'musica'):
    run(['-i', n + '.mp3', '-i', n + '.mp3', '-filter_complex', '[0:a][1:a]acrossfade=d=3:c1=tri:c2=tri,atrim=0:%g' % (D + 0.5), n + '_33.wav'])
V = lufs('voice.wav'); print('voz', V)
# (arquivo, início no vídeo s, dB relativo à voz, duração, fade-in, início dentro do arquivo s, tom)
EV = [('musica_33.wav', 0.0, -21, D, 0.3, 0, 1.0),
      ('amb_33.wav', 0.0, -24, D, 0.2, 0, 1.0),
      ('bite.mp3', 0.28, -17, 1.4, 0.0, 0, 1.0),
      ('creak.mp3', 1.0, -24, 1.6, 0.05, 0, 1.0),
      ('jerk.mp3', 4.68, -21, 1.2, 0.0, 0, 1.0),
      ('scrape.mp3', 8.2, -22, 1.6, 0.03, 0, 1.0),
      ('tear1.mp3', 11.75, -20, 0.62, 0.0, 0, 1.0),
      ('tear2.mp3', 12.45, -20, 0.83, 0.0, 0, 1.0),
      ('tear3.mp3', 13.95, -19, 1.04, 0.0, 0, 1.0),
      ('tail.mp3', 15.3, -25, 2.5, 0.2, 0, 1.0),
      ('release.mp3', 17.85, -18, 1.8, 0.0, 0, 1.0),
      # coração: cada batida é um trecho diferente do arquivo, com tom e volume variados
      ('heart.mp3', 18.75, -22, 0.8, 0.0, 0.0, 1.00), ('heart.mp3', 19.58, -23, 0.8, 0.0, 0.85, 0.97),
      ('heart.mp3', 20.41, -21, 0.8, 0.0, 1.7, 1.03), ('heart.mp3', 21.24, -22, 0.8, 0.0, 2.55, 0.99),
      ('heart.mp3', 22.07, -23, 0.8, 0.0, 3.4, 1.02), ('heart.mp3', 22.9, -24, 0.8, 0.0, 4.25, 0.96),
      ('drip.mp3', 24.0, -26, 1.0, 0.0, 0, 1.0),
      ('tic.mp3', 25.1, -20, 0.52, 0.0, 0, 1.0),
      ('tail.mp3', 26.9, -27, 2.5, 0.3, 0, 0.9),
      ('click.mp3', 31.2, -19, 0.73, 0.0, 0, 1.0)]
L = {n: lufs(n) for n in set(e[0] for e in EV)}
inp = ['-i', 'voice.wav']; fl = []; bg = []
for i, (n, st, rel, dur, fi, ss, tom) in enumerate(EV):
    inp += ['-i', n]; k = i + 1
    g = (V + rel) - L[n]; fo = 0.8 if n.endswith('_33.wav') else min(0.4, dur * 0.3)
    pitch = '' if tom == 1.0 else 'asetrate=44100*%g,aresample=44100,' % tom
    fl.append('[%d:a]aresample=44100,%satrim=%g:%g,asetpts=N/SR/TB,afade=t=in:d=%g,afade=t=out:st=%g:d=%g,aformat=channel_layouts=stereo,volume=%.2fdB,adelay=%d|%d[b%d]'
              % (k, pitch, ss, ss + dur, max(fi, 0.005), max(0, dur - fo), fo, g, st * 1000, st * 1000, i))
    bg.append('[b%d]' % i)
fl.append(''.join(bg) + 'amix=inputs=%d:normalize=0:duration=longest[bg]' % len(bg))
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur=%g,asplit=2[v1][v2]' % D)
fl.append('[bg][v1]sidechaincompress=threshold=0.04:ratio=3:attack=20:release=300[duck]')
fl.append('[v2][duck]amix=inputs=2:normalize=0,atrim=0:%g,loudnorm=I=-14:TP=-1.5:LRA=11[out]' % D)
run(inp + ['-filter_complex', ';'.join(fl), '-map', '[out]', '-ar', '44100', 'final.wav'])
with open('loudness.md', 'w') as f:
    f.write('# Loudness e efeitos — Tubarão\n\n')
    f.write('- Voz isolada: %.1f LUFS (entra na mixagem e o total é normalizado para -14 LUFS, TP -1,5 dB)\n' % V)
    f.write('- Mix final (`final.wav`): **%.1f LUFS**\n\n' % lufs('final.wav'))
    f.write('| Início (s) | Efeito | dB relativo à voz | Duração (s) |\n|---|---|---|---|\n')
    for n, st, rel, dur, fi, ss, tom in EV:
        f.write('| %.2f | %s%s | %d | %.2f |\n' % (st, n.split('.')[0], '' if (ss == 0 and tom == 1.0) else ' (trecho %.2f s, tom %.2f)' % (ss, tom), rel, dur))
print(open('loudness.md').read())

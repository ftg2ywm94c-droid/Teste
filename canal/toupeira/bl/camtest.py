# Conferência da câmera numérica da toupeira: tabela por beat + teste de velocidade.
# Uso: blender -b -P camtest.py -- <saida.md>
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_out = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(HERE, 'camera.md')
sys.argv = [a for a in sys.argv if a != '--'][:1]
exec(open(os.path.join(HERE, 'anim.py')).read())

def fmt(x): return ('%.2f' % x).replace('.', ',')
L = ['# Câmera numérica — toupeira', '',
     'Curvas: pico = cubic-bezier(0.825, 0, 0.15, 1) · pico suave = (0.695, 0, 0.29, 1) · freio = (0.35, 0, 0, 1). Nenhum movimento linear.',
     'Escala = tamanho aparente do assunto (lente ÷ distância até o alvo), 1,00 no começo do movimento. Deslocamento = quanto a câmera anda, em % da distância até o alvo. Deslize: → direita, ← esquerda (na tela).', '']
fail = []
for name, s0, s1, rig in CAM_RIGS:
    L += ['## Mundo %s (%s–%s s)' % (name, fmt(s0), fmt(s1)), '',
          '| # | Início→chegada (s) | Palavra de chegada | Movimento | Curva | Escala | Deslocamento | Deslize | Sobreposição com o anterior |',
          '|---|---|---|---|---|---|---|---|---|']
    prev = None; psd = None; kinds = []
    for i, m in enumerate(rig.moves):
        # escala do movimento isolado: estado sem ele vs com ele, medido na chegada
        La, Ta, Na = rig._eval([x for x in rig.moves if x is not m], m.t1)
        Lb, Tb, Nb = rig._eval(rig.moves[:i + 1] + [x for x in rig.moves[i + 1:] if x.t0 > m.t1 + 99], m.t1)
        Lc, Tc, Nc = rig._eval(rig.moves[:i], m.t1)
        sc_ = apparent(Lb, Tb, Nb) / apparent(Lc, Tc, Nc)
        disp = (Lb - Lc).length / max(1e-6, (Tc - Lc).length) * 100
        ov = '—' if prev is None else ('%s s' % fmt(prev.t1 - m.t0))
        if prev is not None and not (0.3 - 1e-6 <= prev.t1 - m.t0 <= 1.3 + 1e-6): fail.append('%s #%d sobreposição %s s fora de 0,3–1,3' % (name, i + 1, fmt(prev.t1 - m.t0)))
        sd = rig.slide_dir(i)
        if prev is not None and sd == psd and sd != 0: fail.append('%s #%d deslize na mesma direção do anterior' % (name, i + 1))
        kinds.append(m.kind.split(' (')[0])
        if len(kinds) >= 3 and kinds[-1] == kinds[-2] == kinds[-3]: fail.append('%s #%d mesmo movimento 3x seguidas' % (name, i + 1))
        L.append('| %d | %s→%s | "%s" | %s | %s | 1,00→%s | %s%% | %s | %s |' % (i + 1, fmt(m.t0), fmt(m.t1), m.word, m.kind, m.curve.replace('_', ' '),
                 fmt(sc_), ('%.0f' % disp), {1: '→', -1: '←', 0: '— (só escala)'}[sd], ov))
        prev = m; psd = sd
    ser = speed_series(rig.at, s0, s1)
    rows, _vs, gap = speed_test(ser)
    L += ['', 'Teste de velocidade (mínimo entre dois picos ÷ menor pico; passa entre 10% e 85%). Pico = máximo local cujo vale até o vizinho cai abaixo de 85% (ondulação menor é o mesmo movimento):', '',
          '| Pico 1 (s) | Pico 2 (s) | Mínimo entre eles (s) | Razão | Resultado |', '|---|---|---|---|---|']
    for (ta, va, tb, vb, tj, vj, r, ok) in rows:
        L.append('| %s | %s | %s | %.0f%% | %s |' % (fmt(ta), fmt(tb), fmt(tj), r * 100, 'passa' if ok else 'REPROVA'))
        if not ok: fail.append('%s: picos %s/%s razão %.0f%%' % (name, fmt(ta), fmt(tb), r * 100))
    L += ['', 'Maior intervalo entre dois picos: %s s (limite 3,5 s) — %s.' % (fmt(gap), 'passa' if gap <= 3.5 else 'REPROVA')]
    if gap > 3.5: fail.append('%s: intervalo entre picos %s s' % (name, fmt(gap)))
    vmin = min(ser[2:-2], key=lambda x: x[1]); vmax = max(ser, key=lambda x: x[1])
    L += ['', 'Velocidade mínima dentro do mundo: %.3f/s aos %s s (%.0f%% do pico máximo %.3f/s aos %s s).' % (vmin[1], fmt(vmin[0]), vmin[1] / vmax[1] * 100, vmax[1], fmt(vmax[0])), '']
    globals()['SER_' + name.replace('-', '_')] = ser
# fusões: a câmera que sai e a que entra têm que estar andando
for nm, sa, sb, t0, t1 in (('A→C', SER_A, SER_C, 14.70, 15.30), ('C→D', SER_C, SER_D, 21.35, 21.95), ('D→E', SER_D, SER_E, 29.35, 29.95)):
    va = [v for t, v in sa if t0 <= t <= t1]; vb = [v for t, v in sb if t0 <= t <= t1]
    m = min(max(x, y) for x, y in zip(va, vb))
    L.append('Fusão %s (%s–%s s): velocidade mínima %.3f/s — %s.' % (nm, fmt(t0), fmt(t1), m, 'a câmera não para' if m > 0.02 else 'QUASE PAROU'))
    if m <= 0.02: fail.append('fusão %s parou' % nm)
L += ['', '**Resultado: %s**' % ('PASSOU' if not fail else 'REPROVOU — ' + '; '.join(fail))]
open(_out, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

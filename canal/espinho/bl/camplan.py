# Plano de câmera numérico do espinho (regra permanente do Bruno, 23/12/2026). Lido por anim.py depois da cena montada.
# Narração e cenas aprovadas não mudam: só a câmera ganhou números. Cada movimento CHEGA na palavra (t1 = início da palavra).
# Escala = tamanho aparente do assunto (lente / distância), relativa ao começo de cada movimento. "truck" = deslize na tela
# (+ direita, - esquerda), "lift" = sobe/desce. Curvas: pico / pico_suave / freio (tools/camera_num.py).

_R3 = THORN.matrix_world.to_3x3()
_TIPB = thorn_tip_pos(T_BREAK - 1e-3)[0]
def frac_at(t):
    """Face de fratura (no mundo) no tempo t, analítica — igual ao que state_A faz com o espinho."""
    pull = sstep(T_BREAK, T_BREAK + 1.0, t) ** 0.8 if t > T_BREAK else 0.0
    tip = _TIPB + AX * (0.9 * pull) + V(0.04 * pull, 0, 0)
    return tip + _R3 @ (t_off(TZF) + Vector((0, 0, TZF)))
def _frac_frame(t):
    f = frac_at(t); return (f + V(-0.3, -0.7, 0.32), f, 80.0)

tgt0 = TIP0 + AX * 0.32
CAM_A_MOVES = [
    Move(0.00, 1.31, 'freio',      'deriva (entrada do espinho)', 'do limoeiro', scale=1.10, truck=+0.06),
    Move(0.30, 2.60, 'pico_suave', 'push-in de impacto',          'fura',        scale=1.45 / 1.10, truck=-0.10),
    Move(1.35, 3.94, 'pico_suave', 'deriva subindo (virada)',     'mas',         scale=1.08, truck=+0.08, lift=+0.05),
    Move(2.70, 5.05, 'pico_suave', 'empurrão (antecipação)',      'puxa',        scale=1.10, truck=-0.06),
    Move(4.00, 6.71, 'pico_suave', 'desce com a haste',           'quebra',      scale=1.08, truck=+0.05, lift=-0.15),
    Move(5.60, 7.50, 'pico',       'reenquadra na face de fratura (segue a haste)', 'lá dentro', to=_frac_frame),
    Move(6.90, 8.00, 'pico_suave', 'deriva na face de fratura', 'lá dentro → mergulho', scale=1.10, lift=-0.05),
    Move(7.20, 8.60, 'pico',       'mergulho no furo (fusão para o corte)', 'dentro', to=(TIP0 + V(0.05, -0.55, -0.32), TIP0, 60.0)),
]
CAM_A = Rig(TIP0 + V(0.32, -2.45, -0.05), tgt0, 46.0, CAM_A_MOVES)

def _closer(fr, s):          # mesmo alvo e lente, distância ÷ s  -> escala s em relação ao enquadramento fr
    L, T, N = fr; return (T + (L - T) / s, T, N)
W1 = (b(0.15, -2.6, 0.25), b(0.18, 0.0, -0.5), 34.0)          # camadas inteiras (aprovado)
W2 = (b(0.0, -2.6, 0.2), b(0.05, 0.0, -0.36), 34.0)           # camadas inteiras com o fragmento subindo (aprovado)
CAM_B_MOVES = [
    Move(8.10, 9.41, 'pico',        'pull-out de revelação (abre as camadas)', 'mais', to=W1),
    Move(8.40, 11.43, 'pico_suave', 'deriva (incha)',              'incha',       scale=1.10, truck=-0.06),
    Move(10.40, 13.19, 'pico_suave', 'deriva descendo (vermelha)',          'vermelha',    scale=1.10, lift=-0.05),
    Move(12.00, 15.47, 'pico',      'reenquadra nas células',      'cercam',      to=(b(0.08, -1.5, -0.3), b(0.07, 0.0, -0.6), 40.0)),
    Move(14.30, 17.89, 'pico_suave', 'deriva (tentam engolir)',    'mas',         scale=1.08),
    Move(16.80, 19.53, 'pico_suave', 'arco por cima do fragmento', 'o fragmento', scale=1.10, lift=+0.06),
    Move(18.30, 21.30, 'pico',      'reenquadra abrindo',          'empurra',     to=_closer(W2, 1.45)),
    Move(20.10, 23.12, 'pico',      'pull-out de revelação (camadas inteiras, sobe com o fragmento)', 'cima', to=W2),
    Move(21.90, 25.03, 'pico_suave', 'deriva (superfície)',        'da pele',     scale=1.08, truck=-0.06, lift=+0.03),
    Move(23.80, 28.14, 'pico',      'push-in nos anéis do nódulo', 'o isola',     to=(b(0.03, -1.6, -0.05), b(0.05, 0.0, -0.32), 40.0)),
    Move(26.90, 29.87, 'pico_suave', 'push-in até o ponto de entrada', 'escondê-lo', to=(b(0.02, -0.7, 0.05), b(0.0, 0.0, -0.05), 44.0)),
    Move(28.70, 30.60, 'pico_suave', 'deriva (fusão para o dedo)', '(fusão)',     scale=1.08, truck=+0.03),
]
CAM_B = Rig(*_closer(W1, 1.45), CAM_B_MOVES)

tE = TIP0 + V(0, 0, 0.16)
_E_END = (TIP0 + V(0.3, -1.8, -0.15), tE, 52.0)
CAM_END_MOVES = [
    Move(29.80, 30.72, 'pico',       'pull-out de revelação (dedo com o nódulo)', 'meses', to=_E_END),
    Move(29.90, 32.90, 'pico_suave', 'deriva final (continua andando no último quadro)', '(fim)', scale=1.10, truck=-0.05),
]
CAM_END = Rig(*_closer(_E_END, 1.45), CAM_END_MOVES)
CAM_RIGS = [('A', 0.0, 8.6, CAM_A), ('B', 8.1, 30.3, CAM_B), ('A-fim', 29.8, DUR, CAM_END)]

# Plano de câmera numérico da toupeira (regra permanente do Bruno, 23/12/2026). Lido por anim.py depois da cena montada.
# Cada movimento CHEGA na palavra (t1 = início da palavra no vídeo = tempo da voz + 0,60 s). Escala = tamanho aparente
# do assunto (lente ÷ distância), relativa ao começo de cada movimento. truck = deslize na tela (+ direita, − esquerda),
# lift = sobe/desce (m). Curvas: pico / pico_suave / freio (tools/camera_num.py). fr(alvo, direção, altura do quadro, lente).
def _closer(F, s):
    L, T, N = F; return (T + (L - T) / s, T, N)
def shift(F, dx):
    """desloca o enquadramento na tela: + direita, − esquerda (câmera e alvo juntos)."""
    L, T, N = F; r = (T - L).normalized().cross(UP).normalized(); return (L + r * dx, T + r * dx, N)
def _H(F): return (F[1] - F[0]).length * 24.0 / F[2]
# ---------------- mundo A (0–15,30 s): toupeira saindo → mão em raio-X → osso âmbar → dedos dobram
H0 = 0.092
F0 = shift(fr(MID - _f * 0.006 - Vector((0, 0, 0.002)), VD + Vector((0, 0, 0.10)), H0, 50), +0.014)
M1 = Move(0.00, 1.20, 'freio', 'deriva (entrada da toupeira)', 'mão saindo', scale=1.08, lift=-0.008)
EF = Rig(*F0, [M1]).at(1.20)                                     # quadro do fim (loop com a abertura)
_d2 = (VD * 0.5 + NRM * 0.5).normalized()
F2 = shift(fr(P_PALM.lerp(P_AMB, 0.55), _d2, _H(EF) / 1.43, 70), -0.006)
F3 = fr(P_PALM, NRM, _H(F2) / 0.74, 85)
_pre = [Move(0.00, 3.48, 'freio', '', '', to=F2), Move(2.20, 3.40, 'freio', '', '', scale=1.08, lift=-0.004), Move(2.30, 4.79, 'pico', '', '', to=F3)]
_L3, _T3, _N3 = Rig(*F0, _pre).at(6.10); _r3 = (_T3 - _L3).normalized().cross(UP).normalized()
_d4 = (_L3 - _T3).normalized(); _H4 = _H(F3) / 1.40
F4 = (P_AMB + _d4 * (_H4 * 100 / 24.0) - _r3 * (1.5 * (P_AMB - _T3).dot(_r3)) + Vector((0, 0, -0.010)), P_AMB.copy(), 100.0)   # push-in no âmbar sem deslize lateral
_s5 = 30.0 if rot_about(NRM, FDIR, 30).dot(TSIDE) > 0 else -30.0
_d5 = rot_about(NRM, FDIR, _s5); _d5.z = max(_d5.z, 0.38); _d5.normalize()                 # olhando para baixo: fundo de grama, não céu
F5 = fr(P_AMB.lerp(P_PALM, 0.30), _d5, _H(F4) / 0.80, 100)
F7 = fr(P_PALM + FDIR * 0.004, rot_about(NRM, FDIR, -0.4 * _s5), _H(F5) / 1.14 / 0.88, 100, up=-0.020)
F8 = fr(P_AMB, rot_about(NRM, FDIR, -0.2 * _s5), _H(F7) / 1.35, 100)
# abertura (pedido do Bruno): a casa e o quintal vistos de fora; a câmera desce dando zoom na grama até o montinho
_sdw = _hd.cross(UP).normalized()
FW = (MOUND - _hd * 2.8 - _sdw * 0.4 + Vector((0, 0, 1.75)), MOUND + _hd * 6.0 + Vector((0, 0, 0.40)), 20.0)
CAM_A_MOVES = [
    Move(0.00, 2.05, 'pico', 'mergulho: casa e quintal → zoom na grama → montinho com a toupeira saindo', 'toupeira', to=F0),
    Move(1.45, 3.48, 'freio', 'acompanha a toupeira saindo e entra na mão (pele vira raio-X)', 'dedo', to=F2),
    Move(2.20, 3.40, 'freio', 'deriva descendo para a mão que acende', 'dedo', scale=1.08, lift=-0.004),
    Move(2.30, 4.79, 'pico_suave', 'reenquadra: mão inteira em raio-X', 'Mas', to=F3),
    Move(3.50, 6.10, 'pico_suave', 'push-in no osso âmbar', 'dedo.', to=F4),
    Move(4.82, 8.75, 'pico_suave', 'abre e gira 30° para o corte de lado', 'foice', to=F5),
    Move(7.55, 10.09, 'pico_suave', 'deriva até o polegar (só escala)', 'polegar', scale=1.14),
    Move(8.95, 13.69, 'pico_suave', 'órbita acompanhando os dedos dobrando', 'dobra', to=F7),
    Move(12.40, 15.30, 'pico_suave', 'push-in pela textura do osso (fusão para o embrião)', 'embrião (fim)', to=F8),
]
CAM_A = Rig(*FW, CAM_A_MOVES)
# ---------------- mundo C (14,70–21,95 s): embrião
_ct = CX + Vector((0.0030, 0.0, 0.0)); _dc = Vector((0.0, -1.0, 0.12))
CF1 = fr(_ct, _dc, 0.050, 100)
CF10 = fr(CX + FALC_PTS[11] + Vector((0.0, 0.0, 0.002)), rot_about(_dc, UP, -12), 0.050 / 1.10 / 1.40, 100)
CAM_C_MOVES = [
    Move(14.70, 15.61, 'pico', 'pull-out de revelação (osso → mãozinha do embrião)', 'dedos', to=CF1),
    Move(14.95, 17.06, 'pico_suave', 'deriva sobre os dedos se formando', 'primeiro', scale=1.10, truck=+0.003, lift=+0.003),
    Move(16.00, 20.07, 'pico_suave', 'push-in no ossinho crescendo', 'cresce', to=CF10),
    Move(18.85, 22.10, 'pico_suave', 'pull-out de revelação (embrião → mão adulta)', 'palma', scale=0.69, lift=+0.006),
]
CAM_C = Rig(*_closer(CF1, 1.45), CAM_C_MOVES)
# ---------------- mundo D (21,35–29,95 s): terra em corte
DF1 = shift((TGT_D + Vector((-0.025, -0.300, 0.035)), TGT_D.copy(), 100.0), -0.008)   # T3, com a mão mais inteira no quadro
_DM = [Move(21.35, 22.10, 'pico', 'pull-out (mão adulta escorada na terra)', 'palma', to=DF1),
       Move(21.40, 23.14, 'pico_suave', 'empurra até o osso escorando', 'apoio', scale=1.20, truck=+0.012)]
_L, _T, _N = Rig(*_closer(DF1, 1.45), _DM).at(26.18)
DF13 = (_T + rot_about(_L - _T, UP, -15) + Vector((0, 0, -0.010)), _T.copy(), _N / 1.20 * 1.10)
CAM_D_MOVES = _DM + [
    Move(21.90, 26.18, 'pico_suave', 'órbita seguindo a braçada', 'braçada', to=DF13),
    Move(24.95, 28.10, 'pico_suave', 'push-in na terra abrindo', 'caminho', scale=1.32, truck=+0.008),
    Move(26.90, 28.60, 'pico_suave', 'deriva descendo com a terra que cai', 'dedo', scale=1.08, lift=-0.006),
    Move(27.40, 30.10, 'pico_suave', 'pull-out pela terra (sobe para o montinho)', '(fim)', scale=0.69, lift=+0.020),
]
CAM_D = Rig(*_closer(DF1, 1.45), CAM_D_MOVES)
# ---------------- mundo E (29,35–31,2 s): volta à toupeira no montinho (mesmo quadro de 1,20 s)
CAM_E_MOVES = [
    Move(29.35, 30.45, 'pico', 'pull-out de revelação (toupeira no montinho, loop)', 'nunca', to=EF),
    Move(29.70, 32.00, 'pico_suave', 'deriva final (continua andando no último quadro)', '(fim)', scale=1.10, truck=-0.010),
]
CAM_E = Rig(*_closer(EF, 1.45), CAM_E_MOVES)
CAM_RIGS = [('A', 0.0, 15.30, CAM_A), ('C', 14.70, 21.95, CAM_C), ('D', 21.35, 29.95, CAM_D), ('E', 29.35, DUR, CAM_E)]

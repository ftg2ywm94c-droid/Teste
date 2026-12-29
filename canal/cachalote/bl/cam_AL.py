# Câmera numérica compartilhada pelos mundos A (mar) e L (língua): o personagem está no MESMO lugar nos dois
# (mesmo arquivo, mesma pose), então a fusão mar→língua em 2,15–2,75 s é um "match-dissolve" na mão, sem corte.
# Precisa de: tg (centro do personagem na linha d'água), hp (mão direita), Vector, Move, Rig.
T0 = tg + Vector((-0.6, 0.2, 0.0)); L0 = tg + Vector((0.4, -3.2, 6.8)); N0 = 20.0          # = quadro de teste "boca" aprovado
F1 = (tg + Vector((0.0, -0.05, 0.0)) + (L0 - T0) / 1.32, tg + Vector((0.0, -0.05, 0.0)), N0)  # 1,70 s (thumb-1): boca em volta dele
HD = Vector((-0.10, -0.62, 0.42)).normalized()
F2a = (hp + HD * 1.35, hp + Vector((0.02, 0.06, -0.02)), 40.0)                                  # mergulho até a mão (mão aberta na água)
F2b = (hp + Vector((-0.12, -0.70, 0.22)), hp + Vector((0.02, 0.10, -0.04)), 50.0)              # = quadro de teste "língua" aprovado
AL_MOVES = [
    Move(-0.80, 0.80, 'pico_suave', 'deriva de abertura (já em movimento no 1º quadro)', '', scale=1.04, lift=-0.06),
    Move(0.00, 1.64, 'pico', 'M1 push-in sobre o mar: a boca fecha em volta dele', 'fecha', to=F1),
    Move(1.14, 2.45, 'pico_suave', 'M2a mergulho até a mão aberta', '(fusão mar→língua)', to=F2a),
    Move(2.00, 3.40, 'pico_suave', 'M2b push-in na mão afundando a língua', 'língua', to=F2b),
    Move(2.95, 4.19, 'freio', 'M2c acompanha a mão escorregando', 'Mas', scale=1.08, truck=-0.035, lift=-0.015),
    Move(3.30, 5.28, 'pico', 'M3 segue junto do ombro para a garganta (fusão língua→garganta)', 'engolir', scale=1.12, truck=+0.05, lift=-0.04),
]
CAM_AL = Rig(L0, T0, N0, AL_MOVES)
def poe_cam(t):
    L_, T_, N_ = CAM_AL.at(t); cam.location = L_; cam.rotation_euler = (T_ - L_).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = N_; cam_d.dof.use_dof = False

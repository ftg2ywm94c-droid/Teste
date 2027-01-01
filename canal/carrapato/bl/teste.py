# Quadros de teste: cena 1 (carrapato no braço) e cena 2 (corte com a boca cravada).
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
__file__ = os.path.join(HERE, 'cena.py'); exec(open(__file__).read())
from mathutils import Vector
OUT = os.environ.get('OUTA', '/tmp/tk')
os.makedirs(OUT, exist_ok=True)
def look(cam_loc, tgt, lens, focus=None, fstop=4.0):
    CAM.location = cam_loc; CAM.rotation_euler = (Vector(tgt) - Vector(cam_loc)).to_track_quat('-Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(tgt)) - Vector(cam_loc)).length; CAM.data.dof.aperture_fstop = fstop
def worldA(on):
    for l, e in ((SUN, 4.2), (TRIM, 60), (TFILL, 22)): l.data.energy = e * on
    for l, e in ((BKEY, 900), (BFILL, 450), (BRIM, 300)): l.data.energy = e * (1 - on)
which = os.environ.get('WHICH', 'AB')
if 'A' in which:
    worldA(1); look(Vector((1.25, -1.75, 0.8)), Vector((0.1, 0.0, 0.0)), 58, Vector((0.1, -0.03, 0.04)), float(os.environ.get('FS', 1.2)))
    sc.render.filepath = os.path.join(OUT, 'f_A.png'); bpy.ops.render.render(write_still=True)
if 'B' in which:
    worldA(0); tgt = surf_pt + Vector((0.12, 0, -0.18))
    look(tgt + Vector((0.45, -2.2, 0.35)), tgt, 40, surf_pt + Vector((0, -0.1, -0.12)), 0.8)
    sc.render.filepath = os.path.join(OUT, 'f_B.png'); bpy.ops.render.render(write_still=True)

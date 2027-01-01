# prévia de movimento rápida: esconde cabelo em fios, árvores e grama; subsurf 0; workbench sem sombra
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out, w, f0, f1 = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = False; sh.show_cavity = False
for o in bpy.data.objects:
    n = o.name.lower()
    if o.type == "CURVES" or any(k in n for k in ("jacaranda","grass","weed","shrub","tree","plant")):
        o.hide_render = True
    for m in o.modifiers:
        if m.type == "SUBSURF": m.levels = 0; m.render_levels = 0
        if m.type in ("DISPLACE","SOLIDIFY") and "Moca" not in o.name: m.show_render = False
sc.render.resolution_x = w; sc.render.resolution_y = int(w * 16 / 9) // 2 * 2
sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = os.path.abspath(out) + "/p_"
sc.frame_start = f0; sc.frame_end = f1
bpy.ops.render.render(animation=True)

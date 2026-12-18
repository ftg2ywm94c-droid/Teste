import bpy
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
sh=[bpy.data.objects["Moca_TenisL"],bpy.data.objects["Moca_TenisR"]]; arm=bpy.data.objects["Moca_rig"]
bad=[]
for f in list(range(1,220))+list(range(958,1036)):
    sc.frame_set(f); zm=9
    for o in sh:
        e=o.evaluated_get(dg); m=e.to_mesh(); W=o.matrix_world; zm=min(zm,min((W@v.co).z for v in m.vertices)); e.to_mesh_clear()
    r=(zm+0.0075)*1000
    if abs(r)>2.5: bad.append((f,round(r,1),round(arm.location.z*1000,1)))
print("RESID", len(bad), bad)

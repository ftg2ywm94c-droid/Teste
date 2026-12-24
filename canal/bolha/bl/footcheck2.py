import bpy
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
shoes=[bpy.data.objects["Moca_TenisL"],bpy.data.objects["Moca_TenisR"]]
gnd=[o for o in bpy.data.objects if o.name.lower().startswith("calcada")]
print("ground", [(o.name, round((o.matrix_world@max(o.data.vertices,key=lambda v:(o.matrix_world@v.co).z).co).z,4)) for o in gnd][:3])
for rng in ((114,219),(958,1036)):
    prev={}; rows=[]
    for f in range(*rng):
        sc.frame_set(f)
        for o in shoes:
            e=o.evaluated_get(dg); m=e.to_mesh(); W=o.matrix_world
            pts=[W@v.co for v in m.vertices]; e.to_mesh_clear()
            lo=sorted(pts,key=lambda p:p.z)[:30]
            c=sum((p for p in lo),start=lo[0]*0)/len(lo); zmin=lo[0].z
            if o.name in prev and zmin<0.0:
                v=(c.xy-prev[o.name].xy).length*30; rows.append((round(v,3),f,o.name[-1],round(zmin,4)))
            prev[o.name]=c
    slide=[r for r in rows if 0.04<r[0]<0.6]
    print(rng,"quadros no chão",len(rows),"deslizando 4-60cm/s:",len(slide),sorted(slide,reverse=True)[:8])
    print("  abaixo de -0.010:",sorted([r for r in rows if r[3]<-0.010],key=lambda r:r[3])[:8])

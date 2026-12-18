# render de faixas de quadros (pula os que já existem): -- out spp width "1-218,958-1035"
import bpy, sys, os
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; spp=int(a[1]); w=int(a[2])
fl=[]
for part in a[3].split(","):
    if "-" in part: x,y=[int(v) for v in part.split("-")]; fl+=list(range(x,y+1))
    else: fl.append(int(part))
sc=bpy.context.scene; r=sc.render; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=0.05
r.resolution_x=w; r.resolution_y=int(w*16/9)//2*2; r.image_settings.file_format="JPEG"; r.image_settings.quality=94
os.makedirs(out,exist_ok=True)
for f in fl:
    p=os.path.join(out,"c_%04d.jpg"%f)
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath=p; bpy.ops.render.render(write_still=True); print("RENDERED",f,flush=True)

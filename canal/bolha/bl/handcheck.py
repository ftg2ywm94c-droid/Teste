import bpy, bmesh, sys
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
frames=[int(x) for x in argv[0].split(',')] if argv else list(range(1,220,2))+list(range(958,1036,3))
DBG=len(argv)>1
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
body=bpy.data.objects['Moca_body']; suit=bpy.data.objects['Human.female_casualsuit02']
def groups(o):
    return {g.index:g.name for g in o.vertex_groups}
def isarm(n): 
    n=n.lower(); return any(k in n for k in ('hand','finger','wrist','lowerarm','upperarm','metacarpal','thumb','shoulder','clavicle'))
def ishand(n):
    n=n.lower(); return any(k in n for k in ('hand','finger','wrist','metacarpal','thumb','lowerarm'))
def classify(o):
    G=groups(o); hand={'L':[], 'R':[]}; torso=set()
    for v in o.data.vertices:
        wa=sum(g.weight for g in v.groups if isarm(G[g.group])); wh={}
        for g in v.groups:
            n=G[g.group]
            if ishand(n):
                s='L' if n.endswith('.L') or n.endswith('_l') else 'R'
                wh[s]=wh.get(s,0)+g.weight
        for s,w in wh.items():
            if w>0.6: hand[s].append(v.index)
        if wa<0.02: torso.add(v.index)
    return hand,torso
for o in (body,suit):
    for md in o.modifiers:
        if md.type in ('SUBSURF','MASK'): md.show_viewport=False
helper={v.index for v in body.data.vertices for g in v.groups if any(k in body.vertex_groups[g.group].name.lower() for k in ('helper','joint')) and g.weight>0.01}
print('helpers',len(helper))
bh,bt=classify(body); bt-=helper; bh={k:[i for i in v if i not in helper] for k,v in bh.items()}; st=classify(suit)[1]
print('hand verts',len(bh['L']),len(bh['R']),'torso',len(bt),len(st))
def tris(o,keep):
    e=o.evaluated_get(dg); m=e.to_mesh(); M=o.matrix_world
    vs=[M@v.co for v in m.vertices]; fs=[tuple(p.vertices) for p in m.polygons if all(i in keep for i in p.vertices)]
    co=[v.copy() for v in vs]; e.to_mesh_clear(); return co,fs
out=[]
for f in frames:
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    bc,bf=tris(body,bt); sc_,sf=tris(suit,st)
    bvh=[BVHTree.FromPolygons(bc,bf), BVHTree.FromPolygons(sc_,sf)]
    e=body.evaluated_get(dg); m=e.to_mesh(); M=body.matrix_world
    res=[]
    for s in 'LR':
        worst=0; dd=[]
        for i in bh[s]:
            p=M@m.vertices[i].co
            for t in bvh:
                loc,n,idx,d=t.find_nearest(p,0.04)
                if loc is None: continue
                depth=-(p-loc).dot(n)
                if DBG: dd.append((round(d*1000,1),round(depth*1000,1),bvh.index(t)))
                if depth>worst: worst=depth
        res.append(worst*1000)
        if DBG: dd.sort(key=lambda x:x[0]); print(s,dd[:8], sum(1 for x in dd if x[1]>0),len(dd))
    e.to_mesh_clear()
    print('F %4d  L %5.1f mm  R %5.1f mm'%(f,res[0],res[1]),flush=True)

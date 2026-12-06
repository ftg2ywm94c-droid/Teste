import json, base64, sys, os, re
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, 'src.html')).read()
full = len(sys.argv) > 1 and sys.argv[1] == 'full'
b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
# legendas: grupos de até 17 caracteres, minúsculas, sem pontuação
W = json.load(open(os.path.join(D, 'words.json')))
caps = []; cur = []; 
def flush():
    if cur: caps.append([cur[0][1], cur[-1][2], ' '.join(w for w, _, _ in cur)])
for w, a, b in W:
    ww = re.sub(r'[.,!?:;…"]', '', w.lower()).strip()
    if not ww: continue
    if cur and (len(' '.join(x for x, _, _ in cur)) + 1 + len(ww) > 17 or a - cur[-1][2] > 0.35):
        flush(); cur = []
    cur.append((ww, a, b))
    if re.search(r'[.,!?:;]$', w): flush(); cur = []
flush()
for i in range(len(caps) - 1): caps[i][1] = min(caps[i + 1][0], caps[i][1] + 0.6) if caps[i + 1][0] - caps[i][1] < 0.6 else caps[i][1] + 0.3
caps[-1][1] += 1.2
caps = [[round(a, 2), round(b, 2), s] for a, b, s in caps]
json.dump(caps, open(os.path.join(D, 'caps.json'), 'w'), ensure_ascii=False)
tex = {}
for f in sorted(os.listdir(os.path.join(D, 'tex'))):
    m = re.match(r'(\w+)_([crn])\.webp$', f)
    if m: tex.setdefault(m.group(1), {})[m.group(2)] = 'data:image/webp;base64,' + b64(os.path.join(D, 'tex', f))
ao = {f[:-5]: 'data:image/webp;base64,' + b64(os.path.join(D, 'tex', 'ao', f)) for f in os.listdir(os.path.join(D, 'tex', 'ao'))}
audio = ('data:audio/mpeg;base64,' + b64(os.path.join(D, 'final.mp3'))) if full and os.path.exists(os.path.join(D, 'final.mp3')) else ''
out = (src.replace('__CAPS__', json.dumps(caps, ensure_ascii=False)).replace('__AUDIO__', audio)
       .replace('__TEX__', json.dumps(tex)).replace('__AO__', json.dumps(ao))
       .replace('__STREET__', b64(os.path.join(D, 'bl', 'atm.glb'))).replace('__GLB_COP__', b64('/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/blender/chars/pol_s.glb'))
       .replace('__GLB_MAN__', b64('/tmp/claude-0/-home-user-Teste/75ff0b99-2c2f-5544-a27b-445f0a9300f0/scratchpad/blender/chars/thf_s.glb')))
dst = '/home/user/Teste/toolkit-roubo-caixa.html' if full else os.path.join(D, 'dev.html')
open(dst, 'w').write(out); print(dst, len(out) // 1024, 'KB', len(caps), 'caps')

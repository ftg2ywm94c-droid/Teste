# Legendas: no máximo 2 palavras e 18 caracteres (regra do vídeo do escorpião) por bloco, sincronizadas palavra por palavra.
import json, re, os
D = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(os.path.join(D, 'words.json')))
caps = []; cur = []
def flush():
    if cur: caps.append([cur[0][1], cur[-1][2], ' '.join(w for w, _, _ in cur)])
for w, a, b in W:
    ww = re.sub(r'[.,!?:;…"]', '', w.lower()).strip()
    if cur and (len(cur) >= 2 or len(' '.join(x for x, _, _ in cur)) + 1 + len(ww) > 18 or a - cur[-1][2] > 0.25): flush(); cur = []
    cur.append((ww, a, b))
    if re.search(r'[.,!?:;]$', w): flush(); cur = []
flush()
for i in range(len(caps) - 1): caps[i][1] = caps[i + 1][0] if caps[i + 1][0] - caps[i][1] < 0.6 else caps[i][1] + 0.3
caps[-1][1] = round(W[-1][2] + 1.0, 2)
caps = [[round(a, 2), round(b, 2), s] for a, b, s in caps]
json.dump(caps, open(os.path.join(D, 'caps.json'), 'w'), ensure_ascii=False)
print(len(caps), max(len(c[2].split()) for c in caps)); [print(c) for c in caps]

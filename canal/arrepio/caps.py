# Legendas (Seção 14): 1–2 palavras por vez, sincronizadas palavra por palavra com a narração (som/words.json).
import json, re, os
D = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(os.path.join(D, 'som', 'cortada', 'words.json')))
def ww(w): return (w.get('word') or w.get('text')) if isinstance(w, dict) else w[0]
VOFF = 0.20                                   # a voz entra em 0,20 s no vídeo (arrepio)
def ab(w): return ((w['start'], w['end']) if isinstance(w, dict) else (w[1], w[2]))
def abv(w): a, b = ab(w); return a + VOFF, b + VOFF
caps = []; cur = []
def flush():
    if cur: caps.append([cur[0][1], cur[-1][2], ' '.join(x for x, _, _ in cur)])
SHORT = {'a', 'o', 'e', 'é', 'de', 'do', 'da', 'no', 'na', 'um', 'te', 'se', 'em', 'que', 'os', 'as', 'ele', 'nem', 'já', 'lá'}
for w in W:
    s = ww(w); a, b = abv(w)
    t = re.sub(r'[.,!?:;…"]', '', s.lower()).strip()
    if not t: continue
    # junta palavra curta com a seguinte (no máximo 2 palavras e 14 caracteres por bloco)
    if cur and (len(cur) >= 2 or len(cur[0][0]) + 1 + len(t) > 14 or cur[0][0] not in SHORT or a - cur[-1][2] > 0.25): flush(); cur = []
    cur.append((t, a, b))
    if re.search(r'[.,!?:;…]$', s): flush(); cur = []
flush()
for i in range(len(caps) - 1): caps[i][1] = caps[i + 1][0] if caps[i + 1][0] - caps[i][1] < 0.6 else caps[i][1] + 0.3
caps[-1][1] = round(abv(W[-1])[1] + 0.6, 2)
caps = [[round(a, 2), round(b, 2), s] for a, b, s in caps]
json.dump(caps, open(os.path.join(D, 'caps.json'), 'w'), ensure_ascii=False)
print(len(caps), 'blocos; máx palavras', max(len(c[2].split()) for c in caps)); [print(c) for c in caps]

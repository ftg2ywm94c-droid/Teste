# Narração do Mark, calma, sem acelerar. Pausas exatas: 0,3 s entre frases e 0,5 s antes do fato final.
import json, subprocess, base64, re, numpy as np, wave
S = ["Isso é o que acontece por dentro quando um carrapato gruda em você.",
     "Ele crava a boca na sua pele e fica ali, bebendo seu sangue, sem você sentir nada.",
     "A saliva dele tem um anestésico natural, então a picada não dói e não coça.",
     "Mas o pior não é o sangue que ele bebe.",
     "É o que ele pode deixar dentro de você.",
     "Se ele estiver infectado, depois de algumas horas grudado, ele transmite a bactéria da febre maculosa direto pro seu sangue.",
     "E o corpo dele vai inchando, dia após dia, enquanto ele continua se alimentando.",
     "Por isso, achou um carrapato, tira na hora: com uma pinça, bem rente à pele, puxando firme, sem esmagar e sem queimar.",
     "Quanto menos tempo ele ficar grudado, menor o risco."]
FINAL = 8  # índice da primeira frase do fato final
req = {'text': ' '.join(S), 'model_id': 'eleven_v3', 'language_code': 'pt', 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}}
json.dump(req, open('req.json', 'w'), ensure_ascii=False)
subprocess.run(['curl', '-s', '-o', 'resp.json', '-X', 'POST', 'https://api.elevenlabs.io/v1/text-to-speech/AER0pA6w0SVtfnFMyfXG/with-timestamps?output_format=mp3_44100_128',
                '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '--data-binary', '@req.json'], check=True)
r = json.load(open('resp.json'))
open('raw.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
al = r.get('normalized_alignment') or r['alignment']
ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
words = []; cur = ''
for k, c in enumerate(ch):
    if c.isspace():
        if cur: words.append([cur, t0, t1]); cur = ''
        continue
    if not cur: t0 = st[k]
    cur += c; t1 = en[k]
if cur: words.append([cur, t0, t1])
words = [w for w in words if re.search(r'\w', w[0])]
def nw(x): return len([w for w in x.split() if re.search(r'\w', w)])
assert len(words) == sum(nw(s) for s in S), (len(words))
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'raw.mp3', '-ac', '1', '-ar', '44100', 'raw.wav'], check=True)
w = wave.open('raw.wav'); SR = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
# limites de cada frase (meio do silêncio entre frases)
idx = 0; spans = []
for s in S:
    n = nw(s); spans.append((idx, idx + n - 1)); idx += n
def env(x):  # energia em janelas de 10 ms
    h = int(SR * 0.01); m = len(x) // h; return np.sqrt((x[:m * h].reshape(m, h) ** 2).mean(1) + 1e-12)
TH = 10 ** (-42 / 20)
out = []; newwords = []; T = 0.0; log = []
for k, (i0, i1) in enumerate(spans):
    lo = 0 if k == 0 else (words[spans[k - 1][1]][2] + words[i0][1]) / 2
    hi = len(a) / SR if k == len(spans) - 1 else (words[i1][2] + words[spans[k + 1][0]][1]) / 2
    seg = a[int(lo * SR):int(hi * SR)]
    e = env(seg); on = np.where(e > TH)[0]
    s0 = max(0, on[0] - 1) * 0.01; s1 = min(len(e), on[-1] + 3) * 0.01  # 10 ms antes, 30 ms de cauda
    seg = seg[int(s0 * SR):int(s1 * SR)].copy()
    f = int(SR * 0.008); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    if k > 0:
        p = 0.5 if k == FINAL else 0.3
        out.append(np.zeros(int(p * SR), np.float32)); T += p
    off = T - (lo + s0)
    for j in range(i0, i1 + 1):
        newwords.append([words[j][0], round(max(T, words[j][1] + off), 3), round(min(T + len(seg) / SR, words[j][2] + off), 3)])
    log.append((S[k][:28], round(T, 2), round(len(seg) / SR, 2)))
    out.append(seg); T += len(seg) / SR
out.append(np.zeros(int(0.25 * SR), np.float32))
y = np.concatenate(out)
o = wave.open('voz.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
json.dump(newwords, open('words.json', 'w'), ensure_ascii=False)
for l in log: print(l)
nw = len(newwords); dur = len(y) / SR
print('PALAVRAS', nw, 'DURACAO', round(dur, 2), 'RITMO', round(nw / dur, 2), 'pal/s', 'RAW', round(len(a) / SR, 2))

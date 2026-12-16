# Narração do 35 (Juliane, a queda de três mil metros): voz Luciano, ElevenLabs eleven_v3, pt, com tempos por caractere (with-timestamps).
# Depois insere silêncio nas pausas do CLAUDE.md (1 s antes da virada, 0,5 s antes da última frase),
# sem mexer na velocidade da voz. Saída: N1_raw.mp3, N1.mp3 (com pausas) e N1_palavras.json (tempos já deslocados).
import json, os, sys, base64, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(HERE, '..', '..', 'roteiros', '35_juliane.md')).read()
body = md.split('## Narração', 1)[1].split('\n', 1)[1].split('## Medição')[0]
txt = ' '.join(l.strip() for l in body.splitlines() if l.strip() and not l.startswith('**') and not l.startswith('Aprovada'))
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/FOhTvAmqIK234DPck9zT/with-timestamps?output_format=mp3_44100_128",
    data=json.dumps({"text": txt, "model_id": "eleven_v3", "language_code": "pt"}).encode(),
    headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
r = json.loads(urllib.request.urlopen(req, timeout=300).read())
raw = os.path.join(HERE, 'N1_raw.mp3'); open(raw, 'wb').write(base64.b64decode(r['audio_base64']))
al = r.get('normalized_alignment') or r['alignment']; ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
words, cur = [], None
for c, a, b in zip(ch, st, en):
    if c.isspace():
        if cur: words.append(cur); cur = None
    else:
        if not cur: cur = {'w': '', 's': a, 'e': b}
        cur['w'] += c; cur['e'] = b
if cur: words.append(cur)
# pausas: 1 s antes da virada 'De noventa e duas', 0,5 s antes da última frase 'A floresta que'
def idx(seq):
    seq = seq.split()
    for i in range(len(words) - len(seq) + 1):
        if all(words[i + k]['w'].strip('“”".,:?!').lower() == seq[k].strip('“”".,:?!').lower() for k in range(len(seq))): return i
    raise SystemExit('não achei: ' + ' '.join(seq))
P = [(idx('De noventa e duas pessoas no'), 1.0), (idx('A floresta que derrubou'), 0.5)]
cuts = [(round((words[i - 1]['e'] + words[i]['s']) / 2, 3), d) for i, d in P]
for w in words: sh = sum(d for t, d in cuts if t <= w['s']); w['s'] += sh; w['e'] += sh
# monta com ffmpeg: trechos + silêncios
parts, prev, fl = [], 0.0, []
for k, (t, d) in enumerate(cuts):
    fl.append(f"[0:a]atrim={prev}:{t},asetpts=PTS-STARTPTS[a{k}];anullsrc=r=44100:cl=mono,atrim=0:{d}[s{k}]"); parts += [f"[a{k}]", f"[s{k}]"]; prev = t
fl.append(f"[0:a]atrim=start={prev},asetpts=PTS-STARTPTS[z]"); parts.append("[z]")
fc = ";".join(fl) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]"
out = os.path.join(HERE, 'N1.mp3')
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-b:a", "128k", out], check=True)
json.dump({'cuts': cuts, 'words': words}, open(os.path.join(HERE, 'N1_palavras.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', len(words), 'palavras', 'cortes', cuts)

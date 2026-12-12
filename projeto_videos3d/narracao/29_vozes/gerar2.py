# Narração do 29 v2 (formato novo): voz Luciano, ElevenLabs eleven_v3, pt, com tempos por caractere (with-timestamps).
# Depois insere silêncio nas pausas do CLAUDE.md (0,5 s antes do dilema, 1 s antes da reviravolta, 0,5 s antes da última frase),
# sem mexer na velocidade da voz. Saída: N2_raw.mp3, N2.mp3 (com pausas) e N2_palavras.json (tempos já deslocados).
import json, os, sys, base64, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
md = open(os.path.join(HERE, '..', '..', 'roteiros', '29_corrida_v2.md')).read()
txt = md.split('## Narração', 1)[1].split('\n\n', 1)[1].strip().replace('\n', ' ')
req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/FOhTvAmqIK234DPck9zT/with-timestamps?output_format=mp3_44100_128",
    data=json.dumps({"text": txt, "model_id": "eleven_v3", "language_code": "pt"}).encode(),
    headers={"xi-api-key": "proxy-injected", "Content-Type": "application/json"})
r = json.loads(urllib.request.urlopen(req, timeout=300).read())
raw = os.path.join(HERE, 'N2_raw.mp3'); open(raw, 'wb').write(base64.b64decode(r['audio_base64']))
al = r.get('normalized_alignment') or r['alignment']; ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
words, cur = [], None
for c, a, b in zip(ch, st, en):
    if c.isspace():
        if cur: words.append(cur); cur = None
    else:
        if not cur: cur = {'w': '', 's': a, 'e': b}
        cur['w'] += c; cur['e'] = b
if cur: words.append(cur)
# pausas: antes de "E agora?", antes de "Ele entra num posto", antes de "Do outro lado da rua"
def idx(seq):
    seq = seq.split()
    for i in range(len(words) - len(seq) + 1):
        if all(words[i + k]['w'].strip('“”".,:?!').lower() == seq[k].lower() for k in range(len(seq))): return i
    raise SystemExit('não achei: ' + ' '.join(seq))
P = [(idx('E agora'), 0.5), (idx('Ele entra num posto'), 1.0), (idx('Do outro lado da rua'), 0.5)]
cuts = [(round((words[i - 1]['e'] + words[i]['s']) / 2, 3), d) for i, d in P]
for w in words: sh = sum(d for t, d in cuts if t <= w['s']); w['s'] += sh; w['e'] += sh
# monta com ffmpeg: trechos + silêncios
parts, prev, fl = [], 0.0, []
for k, (t, d) in enumerate(cuts):
    fl.append(f"[0:a]atrim={prev}:{t},asetpts=PTS-STARTPTS[a{k}];anullsrc=r=44100:cl=mono,atrim=0:{d}[s{k}]"); parts += [f"[a{k}]", f"[s{k}]"]; prev = t
fl.append(f"[0:a]atrim=start={prev},asetpts=PTS-STARTPTS[z]"); parts.append("[z]")
fc = ";".join(fl) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=0:a=1[o]"
out = os.path.join(HERE, 'N2.mp3')
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter_complex", fc, "-map", "[o]", "-ac", "1", "-b:a", "128k", out], check=True)
json.dump({'cuts': cuts, 'words': words}, open(os.path.join(HERE, 'N2_palavras.json'), 'w'), ensure_ascii=False, indent=1)
print('ok', len(words), 'palavras', 'cortes', cuts)

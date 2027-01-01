import json, subprocess, base64, re
T = ("[excited] Isso é o que acontece se você cair num rio congelado. O gelo parece firme... até que racha. "
     "[serious] Em um segundo, você está numa água perto de zero grau. O frio na pele dispara um reflexo: você puxa o ar com força, sem querer. "
     "Se a cabeça estiver embaixo d'água, esse primeiro suspiro é o maior perigo. O coração dispara, a pressão sobe e a respiração fica descontrolada. "
     "[excited] Mas existe a regra um, dez, um. Um minuto pra controlar a respiração. Dez minutos de movimento útil, antes que os músculos esfriem e parem de obedecer. "
     "E cerca de uma hora até desmaiar de hipotermia. Então, calma: vire pro lado de onde você veio, porque ali o gelo aguentou. "
     "Apoie os braços, bata as pernas pra ficar na horizontal... e saia rolando, sem ficar de pé. [whispers] Quem levanta, cai de novo.")
req = {'text': T, 'model_id': 'eleven_v3', 'language_code': 'pt', 'voice_settings': {'stability': 0.0, 'similarity_boost': 0.8}}
json.dump(req, open('req.json', 'w'), ensure_ascii=False)
subprocess.run(['curl', '-s', '-o', 'resp.json', '-X', 'POST', 'https://api.elevenlabs.io/v1/text-to-speech/AER0pA6w0SVtfnFMyfXG/with-timestamps?output_format=mp3_44100_128',
                '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '--data-binary', '@req.json'], check=True)
r = json.load(open('resp.json'))
open('raw.mp3', 'wb').write(base64.b64decode(r['audio_base64']))
al = r.get('normalized_alignment') or r['alignment']
ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
s = ''.join(ch); words = []; i = 0
# remove tags [..] e agrupa palavras
inTag = False; cur = ''; t0 = None; t1 = None
for k, c in enumerate(ch):
    if c == '[': inTag = True; continue
    if inTag:
        if c == ']': inTag = False
        continue
    if c.isspace():
        if cur: words.append([cur, t0, t1]); cur = ''
        continue
    if not cur: t0 = st[k]
    cur += c; t1 = en[k]
if cur: words.append([cur, t0, t1])
F = 1.15
words = [[w, round(a / F, 3), round(b / F, 3)] for w, a, b in words if re.search(r'\w', w)]
json.dump(words, open('words.json', 'w'), ensure_ascii=False)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'raw.mp3', '-af', 'atempo=1.15', '-ar', '44100', 'voice.wav'], check=True)
print(len(words), words[-1])

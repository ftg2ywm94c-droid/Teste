# Efeitos reais do processo (ElevenLabs sound-generation; a chave entra pelo proxy).
import json, subprocess, os, concurrent.futures as cf
L = [
 ('passos', 'calm footsteps of white sneakers walking on a stone paver sidewalk, steady relaxed pace, close, natural, no music', 8.0),
 ('rua', 'quiet Brazilian residential street ambience in the morning, distant birds, faint distant car, light breeze, no music, no voices', 10.0),
 ('atrito', 'soft rhythmic rubbing of a cotton sock against the inside of a sneaker heel, muffled fabric friction, close', 5.0),
 ('estalo', 'tiny soft organic snap of a thin wet fiber breaking, very short, delicate, close microphone', 0.5),
 ('enche', 'slow soft liquid seeping and filling a small pocket, gentle wet bubbling, muffled, calm', 4.0),
 ('aperta', 'soft squishy press on a small water-filled blister, muffled wet squish, gentle', 1.2),
 ('racha', 'dry thin skin cracking and peeling, tiny crisp paper-like crackles, close, delicate', 1.5),
 ('cai', 'tiny light flakes falling and landing softly, faint dry ticks, very quiet', 1.2),
 ('brilho', 'soft warm subtle shimmer swell for cells multiplying, gentle, short, not cartoonish', 1.5),
]
def gen(item):
    n, txt, d = item; out = f'{n}.mp3'
    if os.path.exists(out) and os.path.getsize(out) > 2000: return n, 'cached'
    body = json.dumps({'text': txt, 'duration_seconds': d, 'prompt_influence': 0.5})
    r = subprocess.run(['curl', '-s', '-w', '%{http_code}', '-o', out, '-X', 'POST', 'https://api.elevenlabs.io/v1/sound-generation',
                        '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '-d', body], capture_output=True, text=True)
    return n, r.stdout
with cf.ThreadPoolExecutor(4) as ex:
    for n, st in ex.map(gen, L): print(n, st, flush=True)

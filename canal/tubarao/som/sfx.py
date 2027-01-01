# Efeitos do tubarão (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('amb', 'underwater ambience recorded with a hydrophone in the open ocean, deep soft muffled rumble, gentle distant bubbles, calm, no music, no voices', 20.0),
 ('bite', 'powerful shark jaws snapping shut underwater, deep muffled crunch with low pressure thump, realistic, no music', 1.4),
 ('creak', 'slow deep pressure creak of a strong jaw clamping, low muffled underwater groan, short, no music', 1.6),
 ('jerk', 'big animal head jerking underwater, quick muffled whoosh with a burst of bubbles, short', 1.2),
 ('scrape', 'fine serrated knife edge scraping slowly across a soft surface, delicate gritty rasp, close and quiet', 1.6),
 ('tear1', 'soft wet skin puncture, short gentle wet pop, quiet, close, no gore screams', 0.6),
 ('tear2', 'slow wet squelch of soft fatty tissue parting, short, quiet, close', 0.8),
 ('tear3', 'deeper muffled wet tearing of dense muscle fibres, short, quiet, close', 1.0),
 ('release', 'shark jaw opening and releasing underwater, muffled wet suction release with bubbles, followed by a small sharp snap like a tooth breaking off', 1.8),
 ('tail', 'large shark tail sweeping powerfully underwater, deep muffled whoosh of water moving away', 2.5),
 ('heart', 'slow deep human heartbeat heard from inside the body, muffled low thumps, about 72 beats per minute, no music', 6.0),
 ('tic', 'a tiny hard enamel tick, single small click of a tooth, very short, clean', 0.5),
 ('click', 'small mechanical click of a part rotating into place, soft and satisfying, single click with tiny ratchet, very short', 0.7),
 ('drip', 'one slow thick drop of liquid falling and landing softly underwater, quiet, short', 1.0),
 ('musica', 'minimal calm documentary underscore, soft warm synth pad with gentle pulsing bass, about 105 bpm, curious and calm mood, no drums, no vocals, seamless', 22.0),
]
def gen(item):
    n, txt, d = item; out = f'{n}.mp3'
    if os.path.exists(out) and os.path.getsize(out) > 2000: return n, 'cached'
    body = json.dumps({'text': txt, 'duration_seconds': d, 'prompt_influence': 0.55})
    r = subprocess.run(['curl', '-s', '-w', '%{http_code}', '-o', out, '-X', 'POST', 'https://api.elevenlabs.io/v1/sound-generation',
                        '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '-d', body], capture_output=True, text=True)
    return n, r.stdout
with cf.ThreadPoolExecutor(4) as ex:
    for n, st in ex.map(gen, L): print(n, st, flush=True)

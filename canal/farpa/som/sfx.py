import json, subprocess, os, concurrent.futures as cf
L = [
 ('slide', 'fingertip sliding slowly across a rough wooden table, soft dry friction, close up, quiet', 2.2),
 ('prick', 'tiny sharp wood splinter pricking skin, very short soft tick with a faint squeak, close microphone', 0.6),
 ('snap', 'tiny dry wood splinter snapping, very small crisp crack, short', 0.5),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition, gentle, bright', 1.6),
 ('squish', 'soft wet organic squeeze, small cells squeezing through, squelch, short', 0.6),
 ('swell', 'soft wet viscous bubble slowly inflating, gooey organic swell, quiet', 1.4),
 ('pulse', 'single soft deep warm whoosh pulse, like a day passing, gentle, airy', 1.0),
 ('rustle', 'very soft dry flakes peeling and rustling, tiny crackles, subtle', 2.0),
 ('tick', 'tiny wooden splinter dropping onto a wooden table, two tiny light ticks, bounce, very short', 0.6),
 ('creak', 'soft fibrous organic stretching and tightening, gentle creak of fibers wrapping, subtle', 2.4),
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

import json, subprocess, os, concurrent.futures as cf
L = [
 ('snap', 'single sharp dry bone crack, short and clean, close up, no reverb', 0.7),
 ('xray', 'soft low electronic hum of an x-ray scanner switching on, subtle, short', 1.5),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition, gentle', 1.4),
 ('ooze', 'slow thick liquid oozing and dripping softly, muffled, wet, quiet', 3.0),
 ('squish', 'tiny soft wet squelch, subtle organic, very short', 0.5),
 ('crack', 'plaster cast cracking open, dry crunchy split, short', 0.8),
 ('thud', 'light hollow plaster shell dropping on a wooden table, soft knock, short', 0.6),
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

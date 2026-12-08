import json, subprocess, os, concurrent.futures as cf
L = [
 ('chew', 'person chewing gum with mouth closed, soft wet chewing, close up, quiet, natural', 2.2),
 ('gulp', 'single soft human swallow, gulp, close microphone, short', 0.8),
 ('pages', 'paper calendar pages flipping quickly one after another, accelerating, light paper flutter', 2.4),
 ('plop', 'small soft wet blob sticking to a wet surface, soft squelchy plop, short', 0.6),
 ('splash', 'small object dropping into thick liquid, small soft splash with gentle ripples', 1.2),
 ('fizz', 'gentle soft fizzing and tiny bubbles in liquid, subtle, quiet', 2.5),
 ('tap', 'tiny soft rubbery tap, small particle bouncing off rubber, very short, subtle', 0.6),
 ('gurgle', 'stomach gurgling and rumbling, soft organic low rumble, wet, natural', 3.0),
 ('squish', 'soft wet organic squeeze, tube squeezing, squelch, short', 0.6),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition, gentle, bright', 1.6),
 ('sigh', 'man exhaling a relieved sigh, soft breath out, natural, close', 1.2),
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

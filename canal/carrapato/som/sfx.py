import json, subprocess, os, concurrent.futures as cf
L = [
 ('wind', 'gentle breeze through tall dry pasture grass, soft rustle, calm sunny morning, distant, quiet', 4.0),
 ('crava', 'tiny wet click of something small piercing skin, very short soft squelch, close microphone', 0.5),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition, gentle, bright', 1.6),
 ('gulp', 'soft low liquid pulses, slow rhythmic sucking of fluid through a tiny tube, gentle, wet, quiet', 2.6),
 ('drip', 'soft tiny liquid drips spreading, gentle droplets, small and quiet', 1.8),
 ('clock', 'mechanical wristwatch ticking very fast, accelerated ticking, close, clean', 4.2),
 ('stretch', 'soft rubbery elastic stretching, small balloon slowly inflating, gentle creak, organic', 2.6),
 ('pulse', 'single soft deep warm whoosh pulse, like a day passing, gentle, airy', 1.0),
 ('click', 'small metal tweezers clicking shut, crisp tiny metallic click, short', 0.5),
 ('pop', 'skin stretching then a tiny soft release pop, small and gentle, short', 0.7),
 ('drop', 'tiny light object dropping into a small plastic cup, one soft tick and a tiny rattle, very short', 0.6),
 ('tick', 'mechanical wristwatch ticking at normal speed, calm steady ticks, close', 3.0),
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

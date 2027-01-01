import json, subprocess, os, sys, concurrent.futures as cf
L = [
 ('amb', 'quiet empty bank lobby room tone, low air conditioning hum, subtle', 22),
 ('steps', 'footsteps of rubber soled boots walking slowly on polished stone floor, indoor', 4.5),
 ('bagdrop', 'heavy canvas duffel bag full of tools dropped on stone floor, thud with metal clink', 1.2),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition', 1.4),
 ('xray', 'subtle sci-fi scanning shimmer, soft electronic hum sweep', 2.0),
 ('clunk', 'massive steel bank vault locking bolts sliding and slamming shut, deep heavy metallic clunk', 2.2),
 ('drillmetal', 'power drill drilling into hard steel, high pitched grinding metal, steady', 6.5),
 ('glass', 'small tempered glass plate cracking and shattering inside a metal box', 1.6),
 ('bolts', 'spring loaded steel bolts snapping shut, two sharp metallic clacks', 1.2),
 ('hammerdrill', 'hammer drill drilling into thick concrete wall, rhythmic pounding', 6.0),
 ('rebar', 'drill bit grinding against steel rebar inside concrete, harsh metallic screech', 2.6),
 ('rumble', 'deep low frequency seismic vibration rumble pulse', 3.0),
 ('beep', 'quiet electronic alarm sensor beeping, soft repeating pulses', 3.0),
 ('keypad', 'electronic keypad button beeps, six quick presses', 1.6),
 ('deny', 'electronic access denied error buzz, short', 1.0),
 ('tick', 'mechanical clockwork ticking, precise, close up', 4.0),
 ('fog', 'pressurized security fog cannon blasting, loud continuous hiss of dense fog spraying', 5.0),
 ('siren', 'police car sirens arriving outside, muffled through thick walls', 6.0),
 ('cash', 'stack of paper banknotes being riffled, soft paper flutter', 1.5),
]
def gen(item):
    n, txt, d = item; out = f'sfx/{n}.mp3'
    if os.path.exists(out) and os.path.getsize(out) > 2000: return n, 'cached'
    body = json.dumps({'text': txt, 'duration_seconds': d, 'prompt_influence': 0.5})
    r = subprocess.run(['curl', '-s', '-w', '%{http_code}', '-o', out, '-X', 'POST', 'https://api.elevenlabs.io/v1/sound-generation',
                        '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '-d', body], capture_output=True, text=True)
    return n, r.stdout
with cf.ThreadPoolExecutor(4) as ex:
    for n, st in ex.map(gen, L): print(n, st, flush=True)

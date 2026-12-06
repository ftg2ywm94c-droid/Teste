import json, subprocess, os, concurrent.futures as cf
L = [
 ('rain', 'steady moderate night rain falling on concrete courtyard and puddles, distant, no thunder, continuous', 22),
 ('rainin', 'rain heard from inside a concrete prison cell, muffled rain tapping on small window, soft fluorescent light hum', 22),
 ('saw', 'hacksaw sawing back and forth through a thick steel bar, close up, rhythmic metal scraping', 9.5),
 ('sawslip', 'hacksaw blade slipping and skating on hardened steel, squealing metal screech', 2.0),
 ('clatter', 'small metal hacksaw dropped on concrete floor, metallic clatter', 1.2),
 ('chip', 'single metal spoon striking hard concrete floor, sharp chip impact', 0.6),
 ('sensor', 'quiet electronic sensor beep, single soft pulse', 0.5),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition', 1.4),
 ('steps', 'person running fast on wet concrete in the rain, splashing footsteps', 4.5),
 ('jump', 'person jumping and slapping both palms against a concrete wall, thud', 1.0),
 ('hum', 'low electric microwave sensor field hum, subtle buzzing drone', 10),
 ('detect', 'electronic security detection chirp, two short beeps', 1.0),
 ('fence', 'chain link fence rattling when touched by a hand', 1.5),
 ('alarm', 'prison perimeter alarm, electronic wailing klaxon, distant, outdoors', 10),
 ('doors', 'heavy steel prison cell doors slamming shut in a row, echoing lock bolts', 3.0),
 ('spot', 'large stadium searchlight switching on, heavy electrical clunk and hum', 1.6),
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

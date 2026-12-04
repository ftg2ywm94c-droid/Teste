import json, subprocess, os, concurrent.futures as cf
L = [
 ('rain', 'steady moderate night rain falling on a city sidewalk and wet asphalt, distant, no thunder, continuous', 22),
 ('steps', 'calm footsteps walking on wet stone sidewalk in the rain', 3.5),
 ('beeps', 'cash machine keypad, four soft electronic button beeps', 1.6),
 ('pry', 'steel crowbar prying and scraping a metal panel, creaking strained metal, close up', 7.0),
 ('panel', 'heavy metal panel breaking loose and clanging onto stone pavement', 1.5),
 ('sensor', 'quiet electronic sensor beep, single soft pulse', 0.5),
 ('chirp', 'short digital data transmission chirp, modem burst, quiet', 1.0),
 ('pop', 'small pressurized dye pack bursting inside a metal box, sharp pop then hissing spray of liquid', 2.5),
 ('bar', 'steel crowbar dropped on wet stone pavement, metallic clatter', 1.2),
 ('rustle', 'banknotes paper fluttering and rustling', 1.5),
 ('glove', 'rubber latex glove being pulled off the hand, snap', 0.8),
 ('siren', 'police car siren approaching from a distance in the city at night, wailing', 6.0),
 ('brake', 'car braking hard to a stop on wet asphalt, tyre squeal and water hiss', 2.2),
 ('door', 'car door opening quickly, metal latch click', 1.0),
 ('run', 'person running fast on wet concrete in the rain, splashing footsteps', 5.5),
 ('shout', 'police officer shouting stop from a distance, outdoors, one word', 1.2),
 ('slap', 'wet hand slapping a metal lamp post, short metallic thud', 0.8),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition', 1.4),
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

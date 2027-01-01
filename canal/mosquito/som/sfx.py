# Efeitos do mosquito (ElevenLabs sound-generation; a chave entra pelo proxy). O zumbido é o capricho pedido pelo Bruno.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('buzz_pass', 'a single mosquito flying very close past your ear, high pitched whining buzz getting loud then fading, realistic close recording, no music, no voices', 3.0),
 ('buzz', 'steady high pitched mosquito wing buzz whine, close microphone, continuous, no other sounds', 5.0),
 ('land', 'a tiny insect landing on human skin, extremely soft light dry tick, very short, quiet', 0.5),
 ('fold', 'tiny soft dry rustle of a thin insect mouthpart bending, very short and delicate', 0.7),
 ('tic', 'tiny serrated micro blades clicking into soft tissue, small delicate wet tic tic tic, quiet', 1.2),
 ('saliva', 'tiny soft liquid squirts and drips underwater, delicate and gentle, quiet', 2.5),
 ('suck', 'rhythmic gentle sucking of liquid through a very thin straw, soft wet pulses, close, quiet', 3.0),
 ('room', 'quiet living room ambience in the afternoon, distant street traffic, soft electric fan hum, no music, no voices', 12.0),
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

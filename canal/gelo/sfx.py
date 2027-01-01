import json, subprocess, os, concurrent.futures as cf
L = [
 ('wind', 'cold winter wind blowing softly over a frozen river at dusk, steady, no music', 22),
 ('steps', 'footsteps crunching on thin snow over ice, slow walking', 4.5),
 ('creak', 'thin lake ice creaking under weight, deep groaning then sharp cracking sounds spreading', 2.2),
 ('plunge', 'ice sheet breaking and a person plunging into freezing water, big splash', 2.5),
 ('slosh', 'person treading water in an icy lake, gentle sloshing and splashing, close', 12),
 ('chunks', 'floating ice chunks bumping and clinking together in water', 4),
 ('gasp', 'man gasping sharply from cold shock, one sudden deep inhale', 1.2),
 ('under', 'underwater muffled bubbles and struggling, heard from below the surface', 3.5),
 ('cough', 'man surfacing from water coughing and spluttering', 2.0),
 ('heart', 'fast heartbeat, deep low thumps, close', 6),
 ('pant', 'man breathing very fast and shallow, panicked hyperventilation', 4.5),
 ('calm', 'man taking slow deep calm breaths in the cold', 3.0),
 ('shiver', 'teeth chattering from cold, quiet', 3.0),
 ('climb', 'person climbing out of icy water onto ice, splashing kicks and wet sliding on ice', 3.5),
 ('roll', 'body rolling across snowy ice, soft scraping', 2.5),
 ('crack2', 'sharp single crack of thin ice', 1.0),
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

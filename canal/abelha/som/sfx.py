import json, subprocess, os, concurrent.futures as cf
L = [
 ('buzz_in', 'single honey bee flying close to the microphone and landing, buzzing that fades to silence, outdoors, no music', 2.0),
 ('stab', 'tiny sharp soft click and pierce, very small insect sting into skin, close up, subtle', 0.6),
 ('buzz_def', 'honey bee wings buzzing softly in short bursts while standing still, close, quiet', 4.0),
 ('whoosh', 'soft cinematic air whoosh, smooth camera fly-through transition, gentle', 1.4),
 ('buzz_pull', 'honey bee buzzing loudly and straining, trying to fly away, close', 3.5),
 ('tear', 'small wet soft tearing sound, tiny tissue ripping, subtle and short', 0.8),
 ('pump', 'slow soft muffled low thumps like a tiny pulse heard through flesh, rhythmic, quiet', 4.5),
 ('buzz_weak', 'weak tired honey bee buzzing that stops abruptly, close', 1.5),
 ('tap', 'very light tiny tap of a small insect falling onto skin, soft', 0.5),
 ('scrape', 'fingernail scraping lightly across skin, short soft scratch, close up', 1.6),
 ('pop', 'tiny soft pop as a small splinter comes out of skin, subtle', 0.5),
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

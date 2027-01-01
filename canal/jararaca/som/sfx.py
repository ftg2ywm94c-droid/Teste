# Efeitos reais do processo (ElevenLabs sound-generation; a chave entra pelo proxy).
import json, subprocess, os, concurrent.futures as cf
L = [
 ('leaves', 'single footstep of a sneaker landing on dry crunchy forest leaves, close, natural', 1.0),
 ('hiss', 'snake soft short hiss in a quiet forest, close microphone, not loud', 1.2),
 ('strike', 'very fast snake strike, quick air swish ending in a dry soft thud impact on a leg, short', 0.8),
 ('forest', 'calm Atlantic rainforest ambience in late afternoon, distant birds and insects, gentle leaves, no music', 12.0),
 ('flow', 'muffled underwater blood flow whoosh inside a vein, soft low rumble with gentle heartbeat pulse, calm', 6.0),
 ('cloth', 'fabric strap loosened then pulled tight around a leg, quick cloth tug and squeeze, short', 1.2),
 ('ivdrip', 'single small clear drop falling into an IV drip chamber, tiny liquid plink, hospital, quiet', 0.6),
 ('shimmer', 'soft warm magical shimmer swell, subtle, short, not cartoonish', 1.2),
 ('stick', 'tiny soft wet clicks of particles sticking together underwater, gentle, short', 1.0),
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

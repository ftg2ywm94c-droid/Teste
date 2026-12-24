import json, subprocess, os, concurrent.futures as cf
L = [
 ('pierce', 'curved surgical needle piercing skin, soft short wet puncture, close microphone, quiet', 0.6),
 ('pull', 'thin nylon suture thread pulled through skin, soft smooth squeaky slide, short', 1.4),
 ('cinch', 'tiny thread knot cinched tight, soft quick tug, very short', 0.5),
 ('snip', 'small surgical scissors snipping a thin nylon thread, single crisp tiny snip', 0.5),
 ('slideout', 'thin thread sliding smoothly out of skin, soft quick whisper slide', 1.2),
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

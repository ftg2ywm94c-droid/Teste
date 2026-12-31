# Efeitos do arrepio (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('vento', 'short cold wind gust blowing past outdoors, chilly whoosh, close, no music', 2.0),
 ('frio_amb', 'quiet cold overcast outdoor ambience, light breeze, calm, no music, no voices', 5.0),
 ('esfrega', 'palm rubbing a bare forearm quickly to warm up, soft skin friction swishes, close and detailed', 1.8),
 ('microestalo', 'tiny soft muffled pop, delicate and subtle, close, very short', 0.6),
 ('mas', 'short soft airy whoosh passing by, subtle, cinematic but quiet', 0.8),
 ('pele_amb', 'very quiet soft muffled organic body ambience, faint low hum, calm, no music', 10.0),
 ('pulso', 'soft gentle electric pulse with a faint sparkling shimmer, subtle and quiet, close', 1.6),
 ('contrai', 'short soft taut string tension creak, muscle tightening, subtle organic stretch, close', 1.0),
 ('pop', 'single soft muffled bubble pop, gentle and rounded, close', 0.7),
 ('ar', 'soft warm air gently escaping upward, faint airy hiss fading, calm', 3.0),
 ('onda_pops', 'a quick rippling sequence of many tiny soft muffled pops, each slightly different, spreading outward, gentle', 4.0),
 ('acorde', 'single soft warm minimal piano and pad chord, gentle ending, calm, documentary', 2.0),
 ('musica', 'minimal calm documentary underscore, soft airy pad with a slow gentle pulse, about 105 bpm, curious calm mood, cool tone, no drums, no vocals, seamless', 22.0),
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

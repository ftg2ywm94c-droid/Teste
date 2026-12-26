# Efeitos da toupeira (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('amb_jardim', 'quiet garden morning ambience, soft distant birds, faint breeze in grass, calm, no music, no voices', 20.0),
 ('terra', 'loose moist garden soil crumbling and small clods rolling down a little mound, close, soft and detailed', 2.0),
 ('raiz', 'tiny dry root fiber snapping in soil, very soft short crack, close', 0.5),
 ('acende', 'soft gentle magical shimmer swell, warm and subtle, short, no music', 1.0),
 ('mas', 'single short deep soft low tone hit, cinematic but quiet, documentary', 0.8),
 ('osso', 'light knock on a small hollow bone, soft woody tock, close, single hit', 0.5),
 ('junta1', 'tiny soft knuckle joint click, very quiet, close', 0.5),
 ('junta2', 'small soft cartilage pop, muted and short, very close', 0.5),
 ('junta3', 'gentle tiny finger joint creak, short, quiet', 0.5),
 ('junta4', 'very small soft bone click, muffled, close', 0.5),
 ('junta5', 'tiny soft tendon tick, delicate, close, short', 0.5),
 ('agua', 'deep soft underwater ambience inside a womb, low muffled liquid hum, very few tiny bubbles, calm, no music', 8.0),
 ('cresce', 'slow soft organic creak rising in pitch, growing tissue, muffled and gentle', 2.4),
 ('baque', 'dull soft thud of a small paw pressing into damp packed soil, muffled, close', 0.6),
 ('rasga', 'claws tearing through damp packed earth, gritty scraping dig, close and detailed', 1.6),
 ('puxa', 'soil being pushed back by a small paw, soft gritty sweep, close', 1.2),
 ('desaba', 'small chunk of moist soil breaking off and crumbling down, trickle of falling dirt grains, close', 1.0),
 ('vento', 'light gentle breeze in a garden, soft airy whoosh, calm', 2.0),
 ('musica', 'minimal calm documentary underscore, soft warm marimba and light pad with a gentle pulse, about 105 bpm, curious and calm mood, no drums, no vocals, seamless', 22.0),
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

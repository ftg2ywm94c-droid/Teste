# Efeitos do cachalote (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('mar_amb', 'open ocean surface ambience, gentle waves lapping, light wind, calm, no music, no voices', 6.0),
 ('cabeca_sobe', 'huge mass rising out of the sea, deep water displacement surge, heavy rushing water pouring off, close', 2.2),
 ('mandibula', 'enormous wet jaw closing slowly through water, deep heavy slosh and low creak, close, no roar', 1.6),
 ('boca_amb', 'muffled wet enclosed cavity ambience, low damp resonance, faint dripping, calm, no music', 4.0),
 ('lingua', 'hand pressing slowly into a soft wet slippery surface, gentle squelch, close and detailed', 1.2),
 ('escorrega', 'palm slipping a little on a wet slimy surface, short soft squeak and slide, close', 0.9),
 ('mas', 'single short deep soft low tone hit, cinematic but quiet, documentary', 0.8),
 ('engole', 'deep slow muffled swallow gulp from inside a huge throat, wet and heavy, close', 1.4),
 ('garganta_amb', 'deep muffled internal body ambience, slow low rumble, very faint slow heartbeat, calm, no music', 20.0),
 ('contorno', 'very soft airy glassy shimmer, subtle and short, no music', 1.0),
 ('anel_abre', 'thick soft muscle slowly stretching open, low muffled organic creak, gentle, close', 2.4),
 ('barra', 'tiny soft clean tick, subtle interface click, very quiet', 0.5),
 ('onda1', 'strong slow muscular squeeze, deep muffled wet pressure push, close', 1.9),
 ('onda2', 'heavy organic contraction rolling past, low wet squelch and pressure, muffled', 1.9),
 ('onda3', 'deep throat muscle contraction wave, slow wet compression groan, muffled', 2.1),
 ('onda4', 'final soft muscular push and release, wet muffled slide downward', 1.6),
 ('chega', 'body sliding into a soft wet chamber and settling, muffled soft thud, close', 1.0),
 ('contrai', 'thick muscular pouch slowly tightening around something, deep muffled wet creak and squeeze', 3.6),
 ('acido', 'thick liquid gently bubbling and fizzing inside a closed chamber, muffled, slow, calm', 6.0),
 ('apaga', 'very soft slow muffled exhale fading out, quiet, close', 1.5),
 ('musica', 'minimal calm documentary underscore, soft deep pad with a slow gentle pulse, about 105 bpm, curious calm mood, subtle oceanic tone, no drums, no vocals, seamless', 22.0),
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

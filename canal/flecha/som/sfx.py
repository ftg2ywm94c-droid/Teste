# Efeitos da flecha (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual. Sem música.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('assobio', 'arrow flying fast past the listener, rising whistle whoosh through air, close, realistic, no music', 1.6),
 ('baque', 'arrow hitting a body, dull heavy thud with a short fabric punch, realistic, close, no scream', 0.8),
 ('resp_cortada', 'man gasping sharply in pain, one short cut breath, close, realistic, no words', 1.0),
 ('travessia', 'muffled low underwater-like whoosh moving inward, soft organic rumble, cinematic, quiet', 1.4),
 ('pulso_baixo', 'single deep low soft sub pulse, subtle tension hit, no music', 1.2),
 ('rasgo', 'short dry tearing of wet tissue, quick and subtle, not gory, close', 0.8),
 ('batimento', 'fast muffled heartbeat heard from inside the body, steady accelerated rhythm about 120 bpm, low thumps', 4.0),
 ('batimento_sobe', 'muffled heartbeat getting faster and louder, from inside the body, tension rising', 3.0),
 ('ofegante', 'man breathing fast and shallow, nervous panting, close, realistic, no words', 3.0),
 ('rasgo_volta', 'slow low tearing sound of soft tissue ripping, muffled, tense, not gory', 2.5),
 ('resp_presa', 'man sharply inhaling and holding his breath in shock, close, realistic, no words', 1.2),
 ('gotejar', 'slow thick liquid drops dripping onto fabric, soft muffled drips, close', 2.5),
 ('campo', 'quiet open field ambience at sunset, light breeze, distant birds, calm, no music, no voices', 6.0),
 ('resp_curta', 'man taking short controlled careful breaths, trying to stay calm, close, realistic, no words', 3.0),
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

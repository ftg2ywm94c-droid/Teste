# Efeitos do tiro (ElevenLabs sound-generation; a chave entra pelo proxy, aqui vai 'dummy'). Um efeito por passo, nenhum repetido igual. Sem música. Sem gore.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('estampido', 'muffled deep gunshot heard in extreme slow motion, low boomy thump with a long soft tail, cinematic, not loud, no music', 1.4),
 ('zumbido', 'low deep whoosh of a small projectile passing close by in slow motion, airy rumble, cinematic, no music', 1.3),
 ('impacto', 'short dry muffled impact of a small object hitting skin and flesh, dull thud, not gory, close', 0.7),
 ('abertura', 'soft muffled tearing of thin fabric, slow and subtle, quiet, cinematic', 1.0),
 ('esmagamento', 'short wet fibrous crushing squelch, muffled and subtle, not gory', 0.9),
 ('estiramento', 'deep low rubbery elastic stretch sound, like a thick balloon expanding fast, muffled, cinematic', 1.6),
 ('volta', 'soft elastic snap back with a gentle wobble, low muffled rubber sound', 1.2),
 ('baque', 'short low dull muffled thump of something stopping inside soft material', 0.7),
 ('crepitar', 'very quiet fine granular crackle, tiny particles, close and soft', 2.0),
 ('jato', 'short squirt of water from a plastic syringe onto skin, light splash, close, realistic', 1.2),
 ('gotejar', 'a few soft water drops dripping onto skin and gauze, quiet, close', 1.8),
 ('tilintar', 'soft muffled metallic clink of small surgical tweezers, gentle, distant', 0.9),
 ('grave', 'single soft low sub bass swell, subtle, calm, no music', 1.6),
 ('rangido', 'slow soft fibrous creaking, organic tissue tightening, low and calm, cinematic', 4.5),
]
def gen(item):
    n, txt, d = item; out = f'{n}.mp3'
    if os.path.exists(out) and os.path.getsize(out) > 2000: return n, 'cached'
    body = json.dumps({'text': txt, 'duration_seconds': d, 'prompt_influence': 0.55})
    r = subprocess.run(['curl', '-s', '-w', '%{http_code}', '-o', out, '-X', 'POST', 'https://api.elevenlabs.io/v1/sound-generation',
                        '-H', 'xi-api-key: dummy', '-H', 'Content-Type: application/json', '-d', body], capture_output=True, text=True)
    return n, r.stdout
if __name__ == '__main__':
    with cf.ThreadPoolExecutor(4) as ex:
        for n, st in ex.map(gen, L): print(n, st, flush=True)

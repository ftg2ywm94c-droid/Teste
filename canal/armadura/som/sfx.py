# Efeitos da armadura (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('amb_ext', 'quiet open field ambience, soft wind, faint distant birds, calm, no music, no voices', 7.0),
 ('golpe_ar', 'heavy steel sword swung fast through the air, short deep whoosh, close', 0.9),
 ('clang', 'steel sword striking a curved steel breastplate, muffled heavy clang with short dull ring, close, realistic', 1.6),
 ('raspa', 'steel blade scraping and sliding across a curved steel plate, short metallic screech, close', 0.9),
 ('corte_abre', 'deep low soft cinematic whoosh, smooth and calm, documentary transition', 1.2),
 ('interior_amb', 'very quiet muffled low hum, soft padded fabric room tone, calm, no music', 8.0),
 ('desliza', 'steel blade slowly gliding along metal plate, soft quiet metallic hiss, close', 1.4),
 ('baque', 'heavy dull thud into a thick padded quilted jacket under steel plate, deep muffled impact, close', 1.2),
 ('tecido_couro', 'quilted cloth and leather straps creaking and rustling as a body moves in armour, close', 1.6),
 ('manopla', 'armoured steel gauntlet gripping a sword blade, metal fingers closing with a firm metallic clink and creak, close', 1.2),
 ('estocada', 'short firm thrust of a sword held like a spear, quick low swish and armour rattle, close', 1.0),
 ('placas', 'steel armour plates on a shoulder and arm sliding over each other as the arm rises, metallic scrape and soft clank, close', 1.8),
 ('aneis', 'chainmail rings tinkling and shifting softly as a sword point pushes into the mail, delicate metallic jingle, close', 1.4),
 ('musica', 'minimal calm documentary underscore, soft low strings pad with a slow gentle pulse, about 105 bpm, curious calm mood, subtle medieval tone, no drums, no vocals, seamless', 22.0),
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

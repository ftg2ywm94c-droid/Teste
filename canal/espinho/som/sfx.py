# Efeitos do espinho (ElevenLabs sound-generation; a chave entra pelo proxy). Um efeito por passo, nenhum repetido igual.
import json, subprocess, os, concurrent.futures as cf
L = [
 ('amb', 'quiet indoor room tone near an open window, very soft distant birds and faint breeze, calm, no music, no voices', 20.0),
 ('touch', 'fingertip lightly touching a hard sharp plant thorn, tiny soft tap, very close and quiet', 0.6),
 ('press', 'subtle tension of skin being pressed and stretched, faint soft creak, very close and quiet', 1.4),
 ('prick', 'tiny sharp prick of a thorn piercing skin, very short soft pop, close and quiet, no screams', 0.5),
 ('pull', 'hand pulled back quickly, short soft whoosh of air', 0.7),
 ('snap', 'thin dry woody plant thorn snapping, short crisp fibrous crack, close', 0.6),
 ('bead', 'tiny drop of liquid slowly forming, very soft wet glisten, quiet', 0.9),
 ('dive', 'soft muffled whoosh diving into water-like body interior, smooth low swell, short', 1.3),
 ('flow', 'blood rushing through vessels heard from inside the body, soft low pulsing flow, muffled, no music', 5.0),
 ('warm', 'soft gentle warm rising swell, low organic hum growing slowly, calm', 2.2),
 ('cell1', 'small soft organic bubble squelch, gentle and wet, tiny, close', 0.6),
 ('cell2', 'gentle gooey blob sliding into place, soft wet squish, tiny, close', 0.7),
 ('cell3', 'soft round jelly-like cell pressing against wood, small muffled squish, quiet', 0.7),
 ('squeeze', 'soft wet slow squeeze around a hard object, gentle organic pressure, quiet', 1.3),
 ('thud', 'dull soft muffled resistance, small low thump, as if failing to break something, quiet', 0.7),
 ('push', 'slow low creak of soft tissue being pushed upward, deep muffled organic groan, short', 2.6),
 ('wrap', 'soft fibrous wrapping sound, gentle stretching of fibers closing around something, quiet, close', 1.8),
 ('out', 'soft airy whoosh rising out of water, gentle and short', 1.2),
 ('musica', 'minimal calm documentary underscore, soft warm piano and light pad with a gentle pulse, about 105 bpm, curious and calm mood, no drums, no vocals, seamless', 22.0),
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

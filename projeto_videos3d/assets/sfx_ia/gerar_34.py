"""Efeitos do vídeo 34 (O pedreiro que molhava a parede pronta; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_34.py"""
import json, os, urllib.request
FX = {
 'balde_parede.mp3': ("A full bucket of water thrown hard against a concrete wall: a big wet splash slapping the wall, then water dripping and running down, close, no voices, no music", 3),
 'risada_encarregado.mp3': ("One adult man bursting into a loud hearty belly laugh, mocking, short, close, no words, no music", 3),
 'risada_dois.mp3': ("Two adult men walking past laughing out loud together, teasing, short, outdoors, no words, no music", 3),
 'mangueira.mp3': ("A garden hose spraying a steady stream of water onto a concrete wall, constant splashing, outdoors, no voices, no music", 6),
 'obra_ambiente.mp3': ("A construction site in daytime: distant hammering, a cement mixer turning far away, faint city traffic, birds, no voices, no music", 10),
 'cigarras.mp3': ("Loud cicadas buzzing on a very hot still summer afternoon, outdoors, no voices, no music", 8),
 'estalo_fino.mp3': ("A single sharp thin crack of drying plaster on a wall, small dry tick, close, no voices, no music", 1),
 'racha_parede.mp3': ("A concrete wall cracking slowly from top to bottom: a long creaking splitting crackle with small bits of plaster dust falling, close, no voices, no music", 4),
 'rolo_tinta.mp3': ("A paint roller rolling wet paint on a wall, soft rhythmic sticky strokes, close, no voices, no music", 4),
 'giz_risco.mp3': ("A piece of chalk scratching one short tally mark on a rough concrete wall, close, no voices, no music", 1),
 'forno_ding.mp3': ("A kitchen oven timer ding, one bright bell, clean, no voices, no music", 1),
 'balde_chao.mp3': ("A plastic bucket full of water set down and handed over, water sloshing inside, close, no voices, no music", 2),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

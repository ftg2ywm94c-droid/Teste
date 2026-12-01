"""Efeitos do vídeo 24 (The Milkman's Watch; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_24.py"""
import json, os, urllib.request
FX = {
 'estacao_1853.mp3': ("Small wooden 1850s country railway station on a summer morning: birds, light breeze, a steam locomotive idling and hissing softly nearby, distant horse cart, no voices, no music", 10),
 'relogio_bolso.mp3': ("Close up ticking of an old mechanical pocket watch, crisp steady tick tock, quiet, no voices, no music", 6),
 'corrente_relogio.mp3': ("A small brass pocket watch chain jingling as the watch is handed from one hand to another, close up, no voices, no music", 2),
 'locomotiva_partida.mp3': ("Antique wood-burning steam locomotive starting from a station: steam hiss from cylinder cocks, slow heavy chuffs speeding up, clanking side rods, no voices, no music", 8),
 'trem_correndo.mp3': ("Old steam train running fast on a single track in open countryside: rhythmic chuffing, wheels clacking over rail joints, rattling wooden coaches, no voices, no music", 10),
 'apito_vapor.mp3': ("A single long 19th century steam locomotive whistle, distant echo across fields, no voices, no music", 4),
 'apito_alarme.mp3': ("Two short frantic steam locomotive whistle blasts of alarm, then screeching iron brakes, no voices, no music", 4),
 'freio_choque.mp3': ("Iron train wheels screeching under hard braking then a heavy muffled crash of two locomotives meeting, cut short to silence, no voices, no music", 4),
 'camera_antiga.mp3': ("An antique 1850s wooden bellows camera: lens cap removed, a soft click and a puff of magnesium flash, no voices, no music", 3),
 'tempo_passando.mp3': ("A magical time-lapse whoosh with a pocket watch ticking faster and faster, wind and seasons passing, airy, no voices, no music", 4),
 'estacao_1883.mp3': ("Busy 1880s town railway station platform in autumn at noon: murmuring crowd, a steam engine hissing at the platform, footsteps on wooden planks, no music", 10),
 'sino_estacao.mp3': ("A brass station bell ringing twelve quick clear strokes at noon, outdoors, no voices, no music", 5),
 'relogio_ajuste.mp3': ("Winding and turning the hands of a large mechanical tower clock by hand: ratcheting clicks and gears, close up, no voices, no music", 3),
 'trem_passa.mp3': ("A 19th century steam train passing close by at speed: chuffing, rushing wind, wheels clattering, then fading away, no voices, no music", 6),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

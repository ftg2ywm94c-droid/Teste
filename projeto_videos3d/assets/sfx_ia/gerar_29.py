"""Efeitos do vídeo 29 (Seu motorista chegou; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_29.py"""
import json, os, urllib.request
FX = {
 'festa_abafada.mp3': ("A house party heard from outside on a quiet street at 2 am: muffled bass-heavy dance music through walls, faint crowd chatter, no clear vocals", 8),
 'teclado_celular.mp3': ("Fast soft taps typing a short message on a smartphone touchscreen keyboard, close, clean, no voices, no music", 2),
 'mensagem_enviada.mp3': ("A short soft whoosh of a text message being sent on a phone, clean, no voices, no music", 1),
 'trava_carro.mp3': ("Car door locks slamming down all at once inside a car: a hard mechanical clack, close, no voices, no music", 1),
 'destrava_carro.mp3': ("A single car door lock popping up: a small mechanical click inside a car, close, no voices, no music", 1),
 'nota_suspense.mp3': ("A single low ominous cinematic drone note swelling slowly, dark suspense, no melody, no voices", 4),
 'acelera_motor.mp3': ("A car engine revving hard and accelerating fast from inside the cabin, gear change, tires on asphalt, no voices, no music", 4),
 'pop_cartao.mp3': ("A short clean UI pop sound, soft and bright, no voices, no music", 1),
 'posto_ambiente.mp3': ("A 24-hour gas station at night: electric buzz of bright fluorescent lights, a distant car passing, faint police radio chatter far away, no music", 8),
 'carro_passa.mp3': ("A car passing by fast on a street at night, doppler whoosh from left to right, no voices, no music", 3),
 'respira.mp3': ("A person taking one deep shaky breath in and letting it out slowly in relief, close, no words, no music", 3),
 'notificacao.mp3': ("A short pleasant smartphone app notification ping, two soft tones, clean, no voices, no music", 1),
 'tique.mp3': ("A single sharp clock tick, dry, close, no voices, no music", 1),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

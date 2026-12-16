"""Efeitos do vídeo 35 (Ela caiu três mil metros presa na cadeira; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_35.py"""
import json, os, urllib.request
FX = {
 'raio_perto.mp3': ("A very close lightning strike: an instant violent electric crack followed by a huge rolling thunder boom, outdoors in a heavy storm, no voices, no music", 4),
 'metal_rasga.mp3': ("An airplane fuselage ripping open in mid-air: shrieking tearing aluminum, a violent explosive rush of wind and decompression roar, no voices, no music", 4),
 'vento_queda.mp3': ("Roaring wind rushing past while falling from the sky at high speed, constant powerful whooshing air with rain, no voices, no music", 8),
 'cabine_turbulencia.mp3': ("Inside a propeller airliner in heavy turbulence: steady engine drone, overhead bins and trays rattling, the cabin creaking and shaking, no voices, no music", 8),
 'cabine_calma.mp3': ("Inside a propeller airliner cruising calmly: steady soft engine hum and air vents, quiet, no voices, no music", 8),
 'galhos_queda.mp3': ("Something heavy crashing down through a jungle canopy: branches snapping, leaves thrashing and whooshing, several breaks in a row, no voices, no music", 3),
 'baque_mata.mp3': ("A heavy padded seat landing hard on a soft forest floor covered in leaves: one deep thud with leaves rustling, close, no voices, no music", 2),
 'mata_dia.mp3': ("Dense Amazon rainforest ambience in daytime: insects humming, distant exotic birds calling, dripping leaves, no voices, no music", 10),
 'aviao_longe.mp3': ("A small propeller airplane flying high overhead and passing by, distant engine drone fading, heard from under thick forest, no voices, no music", 5),
 'riacho.mp3': ("A small forest stream flowing gently over stones, soft constant babbling water, close, no voices, no music", 8),
 'barco_motor.mp3': ("A small wooden boat with an outboard motor approaching slowly on a river and idling down, no voices, no music", 5),
 'passaros_amanhecer.mp3': ("Rainforest at dawn: gentle birdsong and soft insects, peaceful, no voices, no music", 6),
 'folha_agua.mp3': ("A single leaf landing softly on calm water with a tiny drip, close, no voices, no music", 1),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

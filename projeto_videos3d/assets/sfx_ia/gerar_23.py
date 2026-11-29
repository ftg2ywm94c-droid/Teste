"""Efeitos do vídeo 23 (bastões de contagem; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_23.py"""
import json, os, urllib.request
FX = {
 'moinho_manha.mp3': ("Medieval countryside watermill in the morning: wooden water wheel turning and splashing, stream flowing, songbirds, gentle breeze, no voices, no music", 10),
 'moedas_mao.mp3': ("Small silver coins dropped one by one into an open palm, light metallic clinks stacking, close up, no voices, no music", 4),
 'faca_entalhe.mp3': ("A knife carving short notches into a dry hazel wooden stick, quick sharp wood cuts and scrapes, close up, no voices, no music", 3),
 'madeira_racha.mp3': ("A knife splitting a wooden stick lengthwise, a long crisp wood crack and splintering from top to bottom, close up, no voices, no music", 3),
 'vento_outono.mp3': ("Autumn wind gusting through trees, dry leaves rustling and blowing across a dirt road, no voices, no music", 5),
 'salao_eco.mp3': ("Large medieval stone hall interior ambience, faint echo, a quill scratching on parchment, a distant door creak, quiet, no voices, no music", 10),
 'madeira_encaixe.mp3': ("Two pieces of a split wooden stick pressed together and clicking into place, a tight wooden knock, close up, no voices, no music", 2),
 'anos_passando.mp3': ("A soft magical time-passing whoosh with a slow old clock ticking that speeds up, airy and mysterious, no voices, no music", 4),
 'carroca_rampa.mp3': ("A heavy wooden hand cart full of sticks rolling down a stone ramp, creaking wooden wheels, rattling load, no voices, no music", 5),
 'fornalha_pa.mp3': ("A coal shovel scraping a stone floor and throwing a load of dry wooden sticks into a roaring furnace, whoosh of flames flaring up, no voices, no music", 4),
 'fogo_duto.mp3': ("Fire rushing through a narrow brick chimney flue, roaring whoosh and crackling, rising intensity, no voices, no music", 4),
 'incendio_grande.mp3': ("A huge building on fire at night seen from a river: deep roaring flames, crackling timber, beams cracking and collapsing, distant crowd murmuring, water lapping, no music", 10),
 'brasa_agua.mp3': ("A small burning ember floating on river water, soft hiss and sizzle, gentle water lapping at night, close up, no voices, no music", 4),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

"""Efeitos do vídeo 22 (ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_22.py"""
import json, os, urllib.request
FX = {
 'campo_manha.mp3': ("Open countryside field in the morning: skylarks and songbirds, gentle breeze over grass, distant cows, no voices, no music, calm", 10),
 'ar_enchendo.mp3': ("A large rubber inflatable being filled by an air compressor: steady motor hum, hissing air rushing through a hose, rubber stretching and creaking, no voices, no music", 5),
 'borracha_range.mp3': ("A big inflatable rubber object squeaking and bumping as four men lift it, soft rubbery thumps and squeaks, outdoors, no voices, no music", 3),
 'caminhao_motor.mp3': ("An old 1940s army truck engine idling at night outdoors, low rumbling diesel, steady, no voices, no music", 8),
 'tanques_alto_falante.mp3': ("Recorded sound of tank engines and clanking tracks played loudly through a big outdoor loudspeaker at night, slightly distorted, echoing over a field, no voices, no music", 6),
 'radio_morse.mp3': ("1940s military field radio: crackling static, tuning noise and short morse code beeps, inside a canvas tent, no voices, no music", 5),
 'rio_noite.mp3': ("A wide river flowing gently at night, water lapping against the riverbank, crickets, quiet, no voices, no music", 10),
 'ponte_passos.mp3': ("Many soldiers walking quietly in single file across a wooden floating pontoon bridge at night, boots on planks, water lapping, hushed, no voices, no music", 6),
 'medalha_brilho.mp3': ("A single bright magical chime sparkle, short, clean, no music", 2),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

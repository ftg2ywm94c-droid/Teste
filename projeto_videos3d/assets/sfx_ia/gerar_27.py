"""Efeitos do vídeo 27 (Vire à direita; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_27.py"""
import json, os, urllib.request
FX = {
 'carro_interior.mp3': ("Inside a small car driving at highway speed at night: steady tire roar on asphalt, low engine hum, faint wind noise on the windshield, no voices, no music, no radio", 10),
 'carro_externo.mp3': ("A car driving on an empty highway at night, recorded from outside close to the car: tires on asphalt and engine, steady, no voices, no music", 8),
 'noite_mato.mp3': ("Night countryside by an empty road: crickets and insects, a light wind in tall grass, very distant dog, eerie and calm, no voices, no music", 10),
 'gps_aviso.mp3': ("A navigation app voice-guidance alert chime, two soft rising electronic tones, clean, no voices, no music", 1),
 'recalculando.mp3': ("A navigation app recalculating route: a short soft electronic blip followed by a tiny processing chirp, no voices, no music", 2),
 'freada.mp3': ("A car braking gently from highway speed until it stops on a road shoulder: tires slowing on asphalt, then a short gravel crunch and the stop, no voices, no music", 6),
 'cascalho.mp3': ("A car crawling very slowly forward over a gravel road shoulder: tires crunching small stones, engine idling, no voices, no music", 3),
 'motor_marcha_lenta.mp3': ("A car engine idling at night heard from inside the car, low steady rumble, no voices, no music, no radio", 10),
 'radio_chiado.mp3': ("A car radio losing the station: music fades into harsh static hiss with crackles and short warbling interference, no words, no voices", 5),
 'sinal_perdido.mp3': ("A smartphone signal lost alert: a short descending glitchy electronic beep, no voices, no music", 1),
 'farol_acende.mp3': ("An old car's headlights switching on in the dark: a heavy relay click and a faint electric hum rising, close, no voices, no music", 2),
 'outdoor_zumbido.mp3': ("Old floodlights on a roadside billboard at night: loud electric buzzing with irregular crackles and flickering pops of a failing lamp, no voices, no music", 6),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

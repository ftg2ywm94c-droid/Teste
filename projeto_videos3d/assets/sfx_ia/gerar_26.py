"""Efeitos do vídeo 26 (O 13º andar; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_26.py"""
import json, os, urllib.request
FX = {
 'cabine_ambiente.mp3': ("Inside a quiet office building elevator cabin at night: soft electrical hum of the ceiling light and a faint ventilation fan, no voices, no music", 10),
 'elevador_motor.mp3': ("Elevator cabin descending fast: smooth low motor whine, cable rumble and a soft wind in the shaft, recorded from inside the cabin, no voices, no music", 5),
 'elevador_para.mp3': ("Elevator cabin stopping with a soft heavy thud and a slight metallic shudder, from inside, no voices, no music", 2),
 'elevador_ding.mp3': ("A single soft elevator arrival chime, ding, slightly old and out of tune, in a quiet hallway, no voices, no music", 2),
 'porta_abre.mp3': ("Automatic elevator sliding doors opening: motor hum and steel panels gliding, close up, no voices, no music", 2),
 'porta_fecha.mp3': ("Automatic elevator sliding doors closing slowly with a motor hum, ending in a soft rubber thump, close up, no voices, no music", 4),
 'porta_trava.mp3': ("Elevator doors trying to close, jerking a few centimeters and bouncing back open with a mechanical clunk, no voices, no music", 2),
 'botao_clique.mp3': ("Pressing a metal elevator button, a crisp plastic click with a tiny beep, close up, no voices, no music", 1),
 'interruptor.mp3': ("Flipping a wall light switch off in a large empty office, a click followed by the fading buzz of fluorescent ceiling lights shutting down, no voices, no music", 2),
 'fita_volta.mp3': ("Rewind effect: a cassette tape rewinding fast with a rising warbling whir, then a click, no voices, no music", 2),
 'corredor_ambiente.mp3': ("An empty old hotel corridor late at night: deep silence, very faint low room tone, a distant building creak, eerie, no voices, no music", 10),
 'lampada_pisca.mp3': ("A failing incandescent light bulb flickering: electric crackles and buzzing pops at irregular intervals, close, no voices, no music", 6),
 'interfone_chiado.mp3': ("An old elevator intercom speaker crackling to life: harsh radio static, hiss and electrical pops, no words, no voices, no music", 5),
 'coracao.mp3': ("Slow heavy human heartbeat, deep low thumps, close and tense, no voices, no music", 6),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

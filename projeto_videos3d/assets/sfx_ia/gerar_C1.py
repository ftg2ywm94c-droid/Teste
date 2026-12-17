"""Efeitos da calibração C1 (NÃO POSTAR; espinho no volante; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_C1.py"""
import json, os, urllib.request
FX = {
 'multidao_risada.mp3': ("A small crowd of about ten people on a city sidewalk bursting into loud mocking laughter at once, chuckles and guffaws, outdoors, no music", 4),
 'reuniao_risada.mp3': ("Four coworkers laughing hard together around a meeting table indoors, one slaps the table, small office room, no music", 4),
 'multidao_comemora.mp3': ("A small street crowd cheering and applauding warmly, whistles and claps, outdoors in a neighborhood, no music", 5),
 'catraca_parafuso.mp3': ("A ratchet wrench tightening a steel bolt in short quick clicks, then a final firm metal snug, close, in a garage, no voices, no music", 3),
 'espinho_tira.mp3': ("A heavy steel spike being unscrewed and pulled out of a car steering wheel: a few ratchet clicks then a metallic scrape and a soft ring, close, no voices, no music", 3),
 'caixa_bancada.mp3': ("A heavy cardboard box full of steel parts dropped onto a wooden workbench, a thud with metal rattling inside, garage, no voices, no music", 2),
 'oficina_ambiente.mp3': ("Quiet auto repair garage ambience: distant air compressor hum, a radio far away very faint, occasional tool clink, no voices, no music", 8),
 'escritorio_ambiente.mp3': ("Quiet small police station meeting room ambience: air conditioner hum, a wall clock ticking, distant street outside the window, no voices, no music", 8),
 'cidade_ambiente.mp3': ("Calm small Brazilian town street in the morning: slow cars passing at low speed, birds, distant footsteps, a shop door bell, no voices, no music", 10),
 'placar_vira.mp3': ("A mechanical split-flap scoreboard flipping digits: a fast flutter of flaps then a solid clack, close, no voices, no music", 2),
 'seta_pisca.mp3': ("Car turn signal indicator ticking inside a car, steady relay clicks, close, no voices, no music", 4),
 'moto_passa.mp3': ("A small delivery motorcycle passing slowly by on a city street, gentle engine, no voices, no music", 4),
 'oculos_desliza.mp3': ("A pair of sunglasses sliding down a nose with a tiny plastic slide and a soft click, very close, no voices, no music", 1),
 'espinho_brilho.mp3': ("A sharp metallic shing of a polished steel point catching the light, a clean bright ringing sting, no voices, no music", 2),
 'notas_mesa.mp3': ("Paper banknotes slapped down one by one on a wooden table, betting money, close, no voices, no music", 2),
 'bengala_passos.mp3': ("An old lady walking slowly across a street with a wooden cane tapping on asphalt, slow steps, no voices, no music", 4),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

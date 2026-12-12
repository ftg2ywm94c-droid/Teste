"""Efeitos do vídeo 25 (O alarme dos 5 mísseis; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_25.py"""
import json, os, urllib.request
FX = {
 'bunker_ambiente.mp3': ("Underground Cold War military command bunker at night: low ventilation hum, electrical buzz of fluorescent lights, faint relay clicks from computer cabinets, no voices, no music", 10),
 'sirene_alarme.mp3': ("Loud 1980s military bunker alarm klaxon, a harsh repeating two-tone electronic alert, urgent, slight reverb in a concrete room, no voices, no music", 8),
 'alerta_bipe.mp3': ("Old computer warning beeps from a 1980s control console, three sharp rising electronic beeps, no voices, no music", 2),
 'contador_clique.mp3': ("A mechanical electronic counter display clicking to the next number with a short beep, 1980s control panel, no voices, no music", 1),
 'telefone_fone.mp3': ("Picking up the heavy handset of an old rotary desk telephone: plastic clack, the cradle switch clicks, then a faint dial tone, close up, no voices, no music", 3),
 'telefone_desliga.mp3': ("Putting down the heavy handset of an old desk telephone on its cradle, a firm plastic clack, close up, no voices, no music", 2),
 'radar_varredura.mp3': ("Soft sonar like radar scope sweep ping in a quiet room, a single gentle electronic ping with a short decay, no voices, no music", 3),
 'coracao.mp3': ("Slow heavy human heartbeat, deep low thumps, close and tense, no voices, no music", 6),
 'espaco_ambiente.mp3': ("Deep space ambience near a satellite in orbit: very low airy rumble, faint electronic hum of the satellite, eerie and calm, no voices, no music", 8),
 'brilho_sol.mp3': ("A bright shimmering magical glint sound, airy rising sparkle, short, no voices, no music", 2),
 'pasta_fecha.mp3': ("A cardboard document folder closing on a desk with a soft slap, then a rubber stamp thumped hard on paper, close up, no voices, no music", 2),
 'papel_folhear.mp3': ("Flipping the pages of an old paper logbook on a desk, close up, no voices, no music", 2),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')

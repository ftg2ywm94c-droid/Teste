"""Efeitos do vídeo 28 (A piscina embaixo do reator; ElevenLabs, gerador de efeitos sonoros; a chave é injetada pelo proxy). Uso: python3 gerar_28.py"""
import json, os, urllib.request
FX = {
 'reator_noite.mp3': ("A burning industrial building at night seen from a distance: deep low fire roar, crackling, a hiss of steam, distant metal creaks, wind, no voices, no music, no sirens", 10),
 'porao_alagado.mp3': ("A dark flooded concrete basement: water dripping, slow water lapping against walls, a deep low hum of pipes, eerie reverb, no voices, no music", 10),
 'passos_agua.mp3': ("Three men slowly wading through knee-deep water in a concrete basement: heavy splashing steps in water, reverb, no voices, no music", 6),
 'valvula_gira.mp3': ("A big rusty iron valve wheel being forced open by hand: metal squeal and grinding, a heavy clunk, then water starting to rush through a pipe, no voices, no music", 5),
 'agua_escoando.mp3': ("Large volume of water draining out through big pipes in a concrete basement, rushing and gurgling, reverb, no voices, no music", 8),
 'geiger.mp3': ("A Geiger counter clicking irregularly, getting faster, close, clean, no voices, no music", 5),
 'lanterna_clique.mp3': ("An old metal flashlight switching on: a firm mechanical click, close, no voices, no music", 1),
 'porta_metal.mp3': ("A heavy steel service door opening slowly with a long creak, in a concrete stairwell, no voices, no music", 3),
}
for name, (text, d) in FX.items():
    if os.path.exists(name): print('existe', name); continue
    body = json.dumps(dict(text=text, duration_seconds=d, prompt_influence=0.6)).encode()
    req = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', body,
                                 {'xi-api-key': 'proxy-injected', 'Content-Type': 'application/json'})
    open(name, 'wb').write(urllib.request.urlopen(req, timeout=180).read()); print(name, 'ok')
